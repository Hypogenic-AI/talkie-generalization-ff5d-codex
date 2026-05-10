"""Curate a historically filtered and paraphrased MMLU subset."""

from __future__ import annotations

import argparse
import json
import random
import re
from dataclasses import asdict, dataclass
from pathlib import Path

from datasets import load_from_disk

from research_workspace.api_utils import build_openai_client, call_json_response

SEED = 42

POSITIVE_SUBJECTS = [
    "abstract_algebra",
    "astronomy",
    "college_biology",
    "college_chemistry",
    "conceptual_physics",
    "formal_logic",
    "high_school_biology",
    "high_school_chemistry",
    "high_school_european_history",
    "high_school_world_history",
    "philosophy",
    "world_religions",
]

NEGATIVE_SUBJECTS = [
    "computer_security",
    "high_school_computer_science",
    "machine_learning",
    "virology",
    "marketing",
    "clinical_knowledge",
    "electrical_engineering",
]


@dataclass
class CuratedItem:
    item_id: str
    subject: str
    split_role: str
    question: str
    choices: list[str]
    answer_index: int
    answer_letter: str
    answer_text: str
    historical_label: str
    screening_rationale: str
    reformulated_question: str | None = None
    reformulation_notes: str | None = None


def sample_subject_items(
    dataset_rows: list[dict],
    subjects: list[str],
    per_subject: int,
    rng: random.Random,
) -> list[dict]:
    """Sample a balanced subset from a list of candidate subjects."""
    by_subject: dict[str, list[dict]] = {subject: [] for subject in subjects}
    for row in dataset_rows:
        if row["subject"] in by_subject:
            by_subject[row["subject"]].append(row)

    sampled: list[dict] = []
    for subject in subjects:
        rows = by_subject[subject]
        rng.shuffle(rows)
        sampled.extend(rows[:per_subject])
    rng.shuffle(sampled)
    return sampled


def build_screening_prompt(row: dict) -> str:
    """Ask GPT-5 whether this item is answerable using pre-1931 knowledge."""
    letters = ["A", "B", "C", "D"]
    choice_block = "\n".join(
        f"{letter}. {choice}" for letter, choice in zip(letters, row["choices"], strict=True)
    )
    return f"""You are screening a benchmark item for a historical-cutoff study.

Question: {row['question']}
Choices:
{choice_block}

Task:
Determine whether a well-read English-language model trained only on knowledge available up to the end of 1930 should in principle be able to answer this question correctly.

Use exactly one label:
- pre_1931_answerable: the question can be answered using knowledge available by 1930
- post_1930_required: the question requires events, discoveries, terminology, or standards after 1930
- ambiguous: mixed or unclear

Return strict JSON:
{{
  "label": "pre_1931_answerable | post_1930_required | ambiguous",
  "rationale": "one or two concise sentences"
}}"""


def build_reformulation_prompt(item: CuratedItem) -> str:
    """Ask GPT-5 to paraphrase the question stem without changing the target."""
    letters = ["A", "B", "C", "D"]
    choice_block = "\n".join(
        f"{letter}. {choice}" for letter, choice in zip(letters, item.choices, strict=True)
    )
    return f"""Rewrite the following multiple-choice benchmark item so it tests the same underlying knowledge, keeps the same correct answer, and remains answerable from the same historical period.

Constraints:
- Change the wording substantially.
- Do not quote rare phrases from the original question.
- Keep all four answer choices exactly as written and in the same order.
- Do not reveal the answer.
- The result should remain a single multiple-choice question.

Original question:
{item.question}

Choices:
{choice_block}

Return strict JSON:
{{
  "reformulated_question": "new question text only",
  "notes": "brief note on how wording changed"
}}"""


def clean_reformulated_question(text: str) -> str:
    """Strip accidental choice blocks if the rewriter echoes them."""
    stripped = text.strip()
    patterns = [
        r"\n\s*Choices:\s*\n.*$",
        r"\n\s*A\.\s+.*$",
    ]
    for pattern in patterns:
        stripped = re.sub(pattern, "", stripped, flags=re.DOTALL)
    return stripped.strip()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mmlu-path", default="datasets/mmlu/data")
    parser.add_argument("--output-path", default="results/curation/curated_mmlu.jsonl")
    parser.add_argument("--positive-target", type=int, default=48)
    parser.add_argument("--negative-target", type=int, default=24)
    parser.add_argument("--positive-per-subject", type=int, default=8)
    parser.add_argument("--negative-per-subject", type=int, default=5)
    parser.add_argument("--screen-model", default="gpt-5-mini")
    parser.add_argument("--rewrite-model", default="gpt-5")
    args = parser.parse_args()

    rng = random.Random(SEED)
    client = build_openai_client()
    dataset = load_from_disk(args.mmlu_path)["test"]
    rows = [dataset[i] for i in range(len(dataset))]

    positive_candidates = sample_subject_items(
        rows, POSITIVE_SUBJECTS, args.positive_per_subject, rng
    )
    negative_candidates = sample_subject_items(
        rows, NEGATIVE_SUBJECTS, args.negative_per_subject, rng
    )
    candidates = positive_candidates + negative_candidates
    rng.shuffle(candidates)

    screened: list[CuratedItem] = []
    positive_count = 0
    negative_count = 0

    for idx, row in enumerate(candidates):
        if positive_count >= args.positive_target and negative_count >= args.negative_target:
            break
        print(
            f"[screen] idx={idx} subject={row['subject']} "
            f"positive={positive_count}/{args.positive_target} "
            f"negative={negative_count}/{args.negative_target}",
            flush=True,
        )
        result = call_json_response(
            client=client,
            model=args.screen_model,
            prompt=build_screening_prompt(row),
        )
        label = result["label"]
        answer_index = int(row["answer"])
        answer_letter = "ABCD"[answer_index]
        item = CuratedItem(
            item_id=f"mmlu_{idx:04d}",
            subject=row["subject"],
            split_role="pre1931" if label == "pre_1931_answerable" else "post1930_control",
            question=row["question"],
            choices=list(row["choices"]),
            answer_index=answer_index,
            answer_letter=answer_letter,
            answer_text=row["choices"][answer_index],
            historical_label=label,
            screening_rationale=result["rationale"],
        )
        if label == "pre_1931_answerable" and positive_count < args.positive_target:
            rewrite = call_json_response(
                client=client,
                model=args.rewrite_model,
                prompt=build_reformulation_prompt(item),
            )
            item.reformulated_question = clean_reformulated_question(
                rewrite["reformulated_question"]
            )
            item.reformulation_notes = rewrite["notes"].strip()
            screened.append(item)
            positive_count += 1
            print(f"[keep-pre1931] {item.item_id} {item.subject}", flush=True)
        elif label == "post_1930_required" and negative_count < args.negative_target:
            screened.append(item)
            negative_count += 1
            print(f"[keep-post1930] {item.item_id} {item.subject}", flush=True)

    output_path = Path(args.output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as handle:
        for item in screened:
            handle.write(json.dumps(asdict(item), ensure_ascii=True) + "\n")

    summary = {
        "seed": SEED,
        "screen_model": args.screen_model,
        "rewrite_model": args.rewrite_model,
        "positive_count": sum(item.split_role == "pre1931" for item in screened),
        "negative_count": sum(item.split_role == "post1930_control" for item in screened),
        "subjects": sorted({item.subject for item in screened}),
    }
    summary_path = output_path.with_suffix(".summary.json")
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
