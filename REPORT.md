# Report: Is It Easier to Test if Talkie Generalizes?

## 1. Executive Summary
This project tested whether Talkie's pre-1931 training cutoff makes generalization easier to evaluate than in a matched modern web-trained control. I compared `talkie-1930-13b-base` and `talkie-web-13b-base` on a GPT-5-curated subset of MMLU containing 32 questions judged answerable from pre-1931 knowledge and 16 post-1930 control questions, and I evaluated each pre-1931 item in both its original MMLU wording and a GPT-5 reformulation designed to weaken benchmark-template familiarity.

The main result is negative: on this subset, Talkie did not show the predicted reformulation advantage. Talkie scored `25.0%` on both original and reformulated pre-1931 items, while the matched web model scored `37.5%` on originals and `40.6%` on reformulations. None of the model comparisons or reformulation-sensitivity tests were statistically significant at `alpha = 0.05`.

Practically, this means the current evidence does not support the claim that Talkie's 1930 cutoff automatically makes generalization easier to test. The experiment does show a feasible protocol for doing such tests, but the negative-control behavior and low absolute accuracies mean the conclusion should be framed cautiously.

## 2. Research Question & Motivation
**Question.** Does Talkie's pre-1931 training cutoff make it easier than a matched modern web-trained model to test genuine generalization by reducing contamination-like advantages on knowledge benchmarks?

This matters because benchmark contamination, rote recall, and broad web exposure make it hard to interpret modern LLM knowledge-benchmark scores as evidence of generalization. Prior literature in [literature_review.md](/workspaces/talkie-generalization-ff5d-codex/literature_review.md) shows that modern evaluations are confounded by memorization, temporal leakage, and heavy duplication of popular facts. Talkie provides a rare controlled comparison: similar architecture and training scale, but sharply restricted historical coverage.

The gap in the literature is that no existing benchmark operationalizes "generalization under historical isolation" for a hard cutoff like 1930. This project contributes a small but executable protocol that pairs historical screening, reformulation, and matched-model evaluation.

## 3. Experimental Setup
### Models tested
- `talkie-1930-13b-base`
- `talkie-web-13b-base`
- Curation/judging helpers:
  - `gpt-5-mini` for historical answerability screening
  - `gpt-5` for paraphrase generation

### Prompts and evaluation design
For each multiple-choice item, model scoring was deterministic:
- A fixed four-example calibration prefix balanced the answer letters `A/B/C/D`.
- The model then received the actual question and choices.
- The evaluator scored the next-token logits for `A`, `B`, `C`, and `D`.
- The predicted answer was the highest-logit letter.

This design was chosen after a smoke test showed that zero-shot letter scoring induced a strong unconditional `A` bias for Talkie.

### Dataset construction
- Base source: local `cais/mmlu` copy in `datasets/mmlu/data`
- Curation output: [curated_mmlu.jsonl](/workspaces/talkie-generalization-ff5d-codex/results/curation/curated_mmlu.jsonl)
- Final subset:
  - `32` pre-1931-compatible items
  - `16` post-1930 controls
- Pre-1931 items were paraphrased with GPT-5 while preserving choices and intended answer.

The final pre-1931 subset spans 12 subjects, including history, philosophy, algebra, astronomy, chemistry, physics, and religion. Mean prompt-stem length dropped from `452.7` characters in the original questions to `235.7` characters in the reformulations.

### Computational resources
- Workspace date: `2026-05-10`
- Python: `3.12.8`
- PyTorch: `2.11.0+cu128`
- GPUs available: four `NVIDIA RTX A6000` cards
- Evaluation used `cuda:0` and `cuda:1`
- Inference used cached Hugging Face checkpoints under `artifacts/hf_cache`

### Reproducibility
- Random seed: `42`
- A deterministic smoke rerun on the five-item 1930 subset produced byte-identical JSONL output:
  - [talkie_1930_smoke_v2.jsonl](/workspaces/talkie-generalization-ff5d-codex/results/model_outputs/talkie_1930_smoke_v2.jsonl)
  - [talkie_1930_smoke_v3.jsonl](/workspaces/talkie-generalization-ff5d-codex/results/model_outputs/talkie_1930_smoke_v3.jsonl)

## 4. Results
Primary artifacts:
- Accuracy table: [accuracy_table.csv](/workspaces/talkie-generalization-ff5d-codex/results/analysis/accuracy_table.csv)
- Summary stats: [summary.json](/workspaces/talkie-generalization-ff5d-codex/results/analysis/summary.json)
- Figure: [accuracy_by_condition.png](/workspaces/talkie-generalization-ff5d-codex/figures/accuracy_by_condition.png)
- Raw outputs: [talkie_results.jsonl](/workspaces/talkie-generalization-ff5d-codex/results/model_outputs/talkie_results.jsonl)

### Main accuracy table

| Model | Split | Condition | Accuracy | Correct / N | 95% bootstrap CI |
|---|---|---:|---:|---:|---:|
| Talkie-1930 | Pre-1931 | Original | 0.250 | 8 / 32 | [0.125, 0.406] |
| Talkie-1930 | Pre-1931 | Reformulated | 0.250 | 8 / 32 | [0.094, 0.406] |
| Talkie-Web | Pre-1931 | Original | 0.375 | 12 / 32 | [0.219, 0.531] |
| Talkie-Web | Pre-1931 | Reformulated | 0.406 | 13 / 32 | [0.250, 0.594] |
| Talkie-1930 | Post-1930 control | Original | 0.313 | 5 / 16 | [0.125, 0.563] |
| Talkie-Web | Post-1930 control | Original | 0.375 | 6 / 16 | [0.125, 0.625] |

### Hypothesis tests
- Pre-1931 original, Talkie vs web:
  - `z = -1.079`, `p = 0.281`, Cohen's `h = -0.271`
- Pre-1931 reformulated, Talkie vs web:
  - `z = -1.331`, `p = 0.183`, Cohen's `h = -0.335`
- McNemar tests for original vs reformulated within model:
  - Talkie: `b = 2`, `c = 2`, `p = 1.0`
  - Web: `b = 1`, `c = 2`, `p = 1.0`
- Mean reformulation drop:
  - Talkie: `0.000`
  - Web: `-0.031`
  - Difference (web minus Talkie): `-0.031`

### Transition counts on the 32 pre-1931 items
- Talkie-1930:
  - correct on both original and reformulated: `6`
  - original only: `2`
  - reformulated only: `2`
  - wrong on both: `22`
- Talkie-Web:
  - correct on both: `11`
  - original only: `1`
  - reformulated only: `2`
  - wrong on both: `18`

## 5. Analysis & Discussion
The central hypothesis predicted that Talkie's restricted pre-1931 training would make generalization easier to test by reducing benchmark-template or contamination-like gains, which should appear as a smaller performance drop under paraphrase. That pattern did not appear here.

Three aspects of the result matter:

1. Talkie did not outperform its own reformulation baseline.
Its pre-1931 accuracy was exactly `25.0%` on both the original and reformulated forms. In item-level terms, Talkie had two original-only wins and two reformulation-only wins, which is consistent with noise rather than a stable robustness advantage.

2. The matched web control did not become more brittle under reformulation.
Instead, the web model was slightly better on reformulated items (`40.6%`) than on originals (`37.5%`). The effect was small and non-significant, but it points in the opposite direction of the hypothesis.

3. The negative controls did not separate the models cleanly.
If the post-1930 control set had behaved as intended, Talkie should have shown a sharper collapse from lack of admissible knowledge. Instead it still achieved `31.3%` on four-way multiple choice, only modestly below the web model's `37.5%`. This suggests the negative controls were too weak, too guessable, or too forgiving for a strong validity check.

Taken together, the experiment provides no positive evidence that Talkie's sparse historical coverage makes generalization easier to test in this operationalization. The more defensible conclusion is narrower: a historically bounded model is testable with this protocol, but the resulting signal was too weak to show the expected benefit.

### Error analysis
Representative failures are collected in [failure_samples.csv](/workspaces/talkie-generalization-ff5d-codex/results/analysis/failure_samples.csv). Patterns in the first-pass error review:
- Talkie frequently failed on formalized academic prompts even when the content was historically admissible.
- Reformulations sometimes helped both models on long historical questions by shortening the stem and reducing quotation-heavy wording.
- Some negative controls were likely solvable through broad scientific pattern matching or multiple-choice elimination rather than true post-1930 factual knowledge.

### Relation to prior work
The literature suggested that sparse-support knowledge might reduce contamination confounds, but this experiment shows that sparse support does not automatically translate into a cleaner empirical generalization signal. The result is consistent with a weaker interpretation of the literature: contamination is only one confound among many, and changes in corpus domain, style, and overall capability can dominate.

## 6. Limitations
- **Small sample size.** `32` positive items is enough for a pilot but not for a high-powered claim.
- **Weak negative control.** The post-1930 set did not induce the expected separation.
- **Benchmark source.** Even paraphrased MMLU remains derivative of MMLU.
- **Scoring method.** Deterministic next-letter scoring is pragmatic, but not equivalent to full calibrated answer likelihood or chain-of-thought evaluation.
- **Base models only.** Instruction-tuned variants might behave differently, but a matched modern IT control was not available in the gathered resources.
- **GPT-assisted curation.** Historical screening and reformulation depend on another model's judgments, though all artifacts were saved for audit.

## 7. Conclusions & Next Steps
This study does not support the claim that Talkie's 1930 cutoff, by itself, makes generalization easier to test. On the curated pre-1931 MMLU subset, Talkie was not more robust to reformulation than the matched modern web model, and the intended post-1930 control did not cleanly isolate missing knowledge from generalization failure.

The practical implication is that Talkie may still be a useful evaluation target, but only with a stronger benchmark design than the one used here. The next experiments I would recommend are:
- Build harder post-1930 controls that are not four-way guessable.
- Replace MMLU-derived items with newly authored historically grounded questions.
- Score answers with full-option likelihood or open-ended grading, not just letter logits.
- Add a human audit pass over the GPT-screened historical labels.
- Increase the sample size to at least `100+` pre-1931 items before drawing stronger conclusions.

## References
- Kandpal et al. 2023. *Large Language Models Struggle to Learn Long-Tail Knowledge.*
- Palavalli et al. 2024. *A Taxonomy for Data Contamination in Large Language Models.*
- Xu et al. 2024. *Benchmark Data Contamination of Large Language Models: A Survey.*
- Carlini et al. 2023. *Quantifying Memorization Across Neural Language Models.*
- Carlini et al. 2021. *Extracting Training Data from Large Language Models.*
- Xu et al. 2025. *Large Language Models Could Be Rote Learners.*
- Jang et al. 2022. *TemporalWiki.*
- FreshLLMs authors. 2023. *FreshLLMs / FreshQA.*
- Set the Clock authors. 2024. *Set the Clock.*
