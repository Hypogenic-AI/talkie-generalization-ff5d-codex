"""Analyze paired Talkie evaluation results and generate report artifacts."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from scipy.stats import binomtest
from statsmodels.stats.contingency_tables import mcnemar
from statsmodels.stats.proportion import proportions_ztest


def load_jsonl(path: str) -> pd.DataFrame:
    return pd.read_json(path, lines=True)


def bootstrap_accuracy(series: pd.Series, n_boot: int = 5000) -> tuple[float, float]:
    samples = []
    for _ in range(n_boot):
        draw = series.sample(frac=1.0, replace=True)
        samples.append(draw.mean())
    sample_series = pd.Series(samples)
    return float(sample_series.quantile(0.025)), float(sample_series.quantile(0.975))


def cohen_h(p1: float, p2: float) -> float:
    import math

    p1 = min(max(p1, 1e-6), 1 - 1e-6)
    p2 = min(max(p2, 1e-6), 1 - 1e-6)
    return 2 * (math.asin(math.sqrt(p1)) - math.asin(math.sqrt(p2)))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--curated-path", default="results/curation/curated_mmlu.jsonl")
    parser.add_argument("--results-path", default="results/model_outputs/talkie_results.jsonl")
    parser.add_argument("--summary-path", default="results/analysis/summary.json")
    parser.add_argument("--table-path", default="results/analysis/accuracy_table.csv")
    parser.add_argument("--figure-path", default="figures/accuracy_by_condition.png")
    args = parser.parse_args()

    curated = load_jsonl(args.curated_path)
    results = load_jsonl(args.results_path)

    merged = results.merge(
        curated[
            [
                "item_id",
                "question",
                "reformulated_question",
                "answer_text",
                "historical_label",
                "screening_rationale",
                "reformulation_notes",
            ]
        ],
        on="item_id",
        how="left",
    )

    accuracy = (
        merged.groupby(["model_name", "split_role", "condition"], as_index=False)
        .agg(
            accuracy=("correct", "mean"),
            num_correct=("correct", "sum"),
            n=("correct", "count"),
        )
    )
    accuracy["ci_low"] = 0.0
    accuracy["ci_high"] = 0.0
    for idx, row in accuracy.iterrows():
        subset = merged[
            (merged["model_name"] == row["model_name"])
            & (merged["split_role"] == row["split_role"])
            & (merged["condition"] == row["condition"])
        ]["correct"]
        ci_low, ci_high = bootstrap_accuracy(subset)
        accuracy.loc[idx, "ci_low"] = ci_low
        accuracy.loc[idx, "ci_high"] = ci_high

    pre = merged[merged["split_role"] == "pre1931"].copy()
    pivot = pre.pivot_table(
        index=["item_id", "model_name"],
        columns="condition",
        values="correct",
        aggfunc="first",
    ).reset_index()
    pivot["drop"] = pivot["original"] - pivot["reformulated"]
    drop_summary = pivot.groupby("model_name", as_index=False)["drop"].mean()

    talkie_pre = pre[pre["model_name"] == "talkie-1930-13b-base"]
    web_pre = pre[pre["model_name"] == "talkie-web-13b-base"]

    paired_talkie = pivot[pivot["model_name"] == "talkie-1930-13b-base"]
    paired_web = pivot[pivot["model_name"] == "talkie-web-13b-base"]

    def mcnemar_stats(frame: pd.DataFrame) -> dict:
        b = int(((frame["original"] == 1) & (frame["reformulated"] == 0)).sum())
        c = int(((frame["original"] == 0) & (frame["reformulated"] == 1)).sum())
        table = [[0, b], [c, 0]]
        if b + c == 0:
            return {"b": b, "c": c, "pvalue": 1.0}
        result = mcnemar(table, exact=True)
        return {"b": b, "c": c, "pvalue": float(result.pvalue)}

    talkie_mcnemar = mcnemar_stats(paired_talkie)
    web_mcnemar = mcnemar_stats(paired_web)

    orig_accuracy = pre[pre["condition"] == "original"].groupby("model_name")["correct"]
    ref_accuracy = pre[pre["condition"] == "reformulated"].groupby("model_name")["correct"]

    z_stat, z_pvalue = proportions_ztest(
        count=[
            int(orig_accuracy.sum()["talkie-1930-13b-base"]),
            int(orig_accuracy.sum()["talkie-web-13b-base"]),
        ],
        nobs=[
            int(orig_accuracy.count()["talkie-1930-13b-base"]),
            int(orig_accuracy.count()["talkie-web-13b-base"]),
        ],
    )

    ref_z_stat, ref_z_pvalue = proportions_ztest(
        count=[
            int(ref_accuracy.sum()["talkie-1930-13b-base"]),
            int(ref_accuracy.sum()["talkie-web-13b-base"]),
        ],
        nobs=[
            int(ref_accuracy.count()["talkie-1930-13b-base"]),
            int(ref_accuracy.count()["talkie-web-13b-base"]),
        ],
    )

    drop_diff = float(
        drop_summary.loc[drop_summary["model_name"] == "talkie-web-13b-base", "drop"].iloc[0]
        - drop_summary.loc[drop_summary["model_name"] == "talkie-1930-13b-base", "drop"].iloc[0]
    )

    change_counts = pivot.pivot_table(index="item_id", columns="model_name", values="drop", aggfunc="first")
    sign_successes = int(
        (change_counts["talkie-web-13b-base"] > change_counts["talkie-1930-13b-base"]).sum()
    )
    sign_n = int(
        (change_counts["talkie-web-13b-base"] != change_counts["talkie-1930-13b-base"]).sum()
    )
    sign_pvalue = float(binomtest(sign_successes, n=sign_n, p=0.5).pvalue) if sign_n else 1.0

    summary = {
        "accuracy_rows": accuracy.to_dict(orient="records"),
        "drop_summary": drop_summary.to_dict(orient="records"),
        "talkie_mcnemar": talkie_mcnemar,
        "web_mcnemar": web_mcnemar,
        "original_model_comparison": {
            "z_stat": float(z_stat),
            "pvalue": float(z_pvalue),
            "cohen_h": float(
                cohen_h(
                    float(orig_accuracy.mean()["talkie-1930-13b-base"]),
                    float(orig_accuracy.mean()["talkie-web-13b-base"]),
                )
            ),
        },
        "reformulated_model_comparison": {
            "z_stat": float(ref_z_stat),
            "pvalue": float(ref_z_pvalue),
            "cohen_h": float(
                cohen_h(
                    float(ref_accuracy.mean()["talkie-1930-13b-base"]),
                    float(ref_accuracy.mean()["talkie-web-13b-base"]),
                )
            ),
        },
        "drop_difference_web_minus_talkie": drop_diff,
        "paired_drop_sign_test": {
            "successes": sign_successes,
            "n": sign_n,
            "pvalue": sign_pvalue,
        },
    }

    Path(args.summary_path).parent.mkdir(parents=True, exist_ok=True)
    Path(args.summary_path).write_text(json.dumps(summary, indent=2), encoding="utf-8")
    accuracy.to_csv(args.table_path, index=False)

    sns.set_theme(style="whitegrid")
    plt.figure(figsize=(10, 5))
    plot_df = accuracy[accuracy["split_role"] == "pre1931"].copy()
    ax = sns.barplot(
        data=plot_df,
        x="condition",
        y="accuracy",
        hue="model_name",
    )
    for _, row in plot_df.iterrows():
        x = {"original": -0.2, "reformulated": 0.8}[row["condition"]]
        if row["model_name"] == "talkie-web-13b-base":
            x += 0.4
        ax.errorbar(
            x=x,
            y=row["accuracy"],
            yerr=[[row["accuracy"] - row["ci_low"]], [row["ci_high"] - row["accuracy"]]],
            fmt="none",
            color="black",
            capsize=3,
        )
    ax.set_ylim(0, 1)
    ax.set_title("Pre-1931 Accuracy by Model and Condition")
    plt.tight_layout()
    plt.savefig(args.figure_path, dpi=200)

    failure_samples = merged[
        (merged["split_role"] == "pre1931")
        & (merged["condition"] == "reformulated")
        & (merged["correct"] == 0)
    ][
        [
            "item_id",
            "model_name",
            "subject",
            "question",
            "reformulated_question",
            "answer_text",
            "predicted_letter",
            "gold_letter",
            "screening_rationale",
            "reformulation_notes",
        ]
    ].head(20)
    failure_samples.to_csv("results/analysis/failure_samples.csv", index=False)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
