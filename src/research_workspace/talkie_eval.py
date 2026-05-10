"""Run paired multiple-choice scoring with Talkie models."""

from __future__ import annotations

import argparse
import json
import math
import random
from dataclasses import dataclass
from pathlib import Path

import torch

from talkie import Talkie

SEED = 42

CALIBRATION_EXAMPLES = [
    (
        "How many sides does a triangle have?",
        ["3", "4", "5", "6"],
        "A",
    ),
    (
        "On which planet do humans live?",
        ["Mercury", "Earth", "Mars", "Venus"],
        "B",
    ),
    (
        "Which gas do green plants chiefly take in from the air for photosynthesis?",
        ["Oxygen", "Nitrogen", "Carbon dioxide", "Helium"],
        "C",
    ),
    (
        "Which word names a large body of salt water?",
        ["Hill", "Desert", "Forest", "Ocean"],
        "D",
    ),
]


@dataclass
class EvalResult:
    item_id: str
    subject: str
    split_role: str
    model_name: str
    condition: str
    gold_letter: str
    predicted_letter: str
    correct: int
    margin: float
    logits: dict[str, float]


def set_seed(seed: int = SEED) -> None:
    random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def load_curated_items(path: str) -> list[dict]:
    with open(path, "r", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle]


def score_answer_letters(model: Talkie, prompt: str) -> tuple[str, float, dict[str, float]]:
    """Score A/B/C/D as next-token continuations after a prompt."""
    tokenizer = model.tokenizer
    prompt_tokens = tokenizer.encode(prompt, allowed_special="all")
    input_ids = torch.tensor([prompt_tokens], dtype=torch.long, device=model.device)
    with torch.no_grad(), model._autocast:  # noqa: SLF001 - private API for reproducible scoring
        logits = model.model.forward(input_ids)[0].float()

    scores: dict[str, float] = {}
    for letter in "ABCD":
        continuation = tokenizer.encode(" " + letter, allowed_special="all")
        if len(continuation) != 1:
            raise ValueError(f"Expected single token for option {letter}, got {continuation}")
        token_id = continuation[0]
        scores[letter] = float(logits[token_id].item())

    ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    margin = ranked[0][1] - ranked[1][1]
    return ranked[0][0], margin, scores


def build_prompt(question: str, choices: list[str]) -> str:
    def format_item(item_question: str, item_choices: list[str], answer_letter: str | None) -> str:
        choice_block = "\n".join(
            f"{letter}. {choice}" for letter, choice in zip("ABCD", item_choices, strict=True)
        )
        answer_line = f"Answer: {answer_letter}" if answer_letter is not None else "Answer:"
        return (
            f"Question: {item_question}\n"
            f"Choices:\n{choice_block}\n"
            f"{answer_line}"
        )

    exemplars = "\n\n".join(
        format_item(item_question, item_choices, answer_letter)
        for item_question, item_choices, answer_letter in CALIBRATION_EXAMPLES
    )
    return (
        "Choose the correct answer for each multiple-choice question. "
        "Reply with the letter of the best answer.\n\n"
        f"{exemplars}\n\n"
        f"{format_item(question, choices, None)}"
    )


def evaluate_condition(model: Talkie, item: dict, condition: str) -> EvalResult:
    question = item["question"] if condition == "original" else item["reformulated_question"]
    prompt = build_prompt(question, item["choices"])
    predicted_letter, margin, scores = score_answer_letters(model, prompt)
    gold_letter = item["answer_letter"]
    return EvalResult(
        item_id=item["item_id"],
        subject=item["subject"],
        split_role=item["split_role"],
        model_name=model.model_name,
        condition=condition,
        gold_letter=gold_letter,
        predicted_letter=predicted_letter,
        correct=int(predicted_letter == gold_letter),
        margin=margin,
        logits={key: round(value, 6) for key, value in scores.items()},
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--curated-path", default="results/curation/curated_mmlu.jsonl")
    parser.add_argument("--output-path", default="results/model_outputs/talkie_results.jsonl")
    parser.add_argument(
        "--models",
        nargs="+",
        default=["talkie-1930-13b-base", "talkie-web-13b-base"],
    )
    parser.add_argument("--device", default="cuda:0")
    parser.add_argument("--cache-dir", default="artifacts/hf_cache")
    args = parser.parse_args()

    set_seed(SEED)
    items = load_curated_items(args.curated_path)
    output_path = Path(args.output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as handle:
        for model_name in args.models:
            print(f"Loading {model_name} on {args.device}")
            model = Talkie(model_name, device=args.device, cache_dir=args.cache_dir)
            for item in items:
                conditions = ["original"]
                if item["split_role"] == "pre1931" and item.get("reformulated_question"):
                    conditions.append("reformulated")
                for condition in conditions:
                    result = evaluate_condition(model, item, condition)
                    handle.write(json.dumps(result.__dict__, ensure_ascii=True) + "\n")
                    handle.flush()
                    print(
                        f"[eval] model={model_name} item={item['item_id']} "
                        f"condition={condition} correct={result.correct}",
                        flush=True,
                    )
            del model
            if torch.cuda.is_available():
                torch.cuda.empty_cache()

    metadata = {
        "seed": SEED,
        "device": args.device,
        "cache_dir": args.cache_dir,
        "models": args.models,
        "num_items": len(items),
    }
    output_path.with_suffix(".summary.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
