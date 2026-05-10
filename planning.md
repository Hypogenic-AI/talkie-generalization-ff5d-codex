# Research Plan: Is It Easier to Test if Talkie Generalizes?

## Motivation & Novelty Assessment

### Why This Research Matters
Modern web-trained LLMs are hard to evaluate cleanly on knowledge-heavy benchmarks because strong scores can reflect direct benchmark contamination, approximate contamination, or broad exposure to the same facts in pretraining. If Talkie's pre-1931 training cutoff weakens those contamination pathways, it could provide a cleaner setting for testing whether a model is actually abstracting from sparse evidence rather than replaying heavily repeated modern web knowledge.

### Gap in Existing Work
The literature in [literature_review.md](/workspaces/talkie-generalization-ff5d-codex/literature_review.md) covers memorization, contamination, temporal misalignment, and freshness benchmarks, but it does not provide a concrete evaluation protocol for a historically bounded model like Talkie. Existing benchmarks also do not directly test whether a hard historical cutoff makes the distinction between generalization and rote recall easier to observe.

### Our Novel Contribution
We test a practical, operational version of the hypothesis by pairing Talkie with its matched modern control (`talkie-web-13b-base`) and measuring how each model behaves on:
1. MMLU questions screened to be answerable using pre-1931 knowledge.
2. GPT-5-generated reformulations of those same items that preserve the underlying target knowledge while reducing benchmark-template shortcuts.
3. Post-1930 control questions that Talkie should largely fail for reasons of missing knowledge rather than failed generalization.

### Experiment Justification
- Experiment 1: Compare Talkie and the matched web control on original MMLU questions that are pre-1931-compatible.
  Why needed: establishes a baseline on historically admissible knowledge.
- Experiment 2: Compare the same models on reformulated versions of the same questions.
  Why needed: tests whether performance depends on benchmark-specific wording or answer-template familiarity.
- Experiment 3: Measure the original-to-reformulated accuracy drop for each model.
  Why needed: the central hypothesis predicts the matched modern web model should have more to lose if it benefits more from contamination-like exposure.
- Experiment 4: Evaluate a post-1930 negative-control subset.
  Why needed: separates missing world knowledge from genuine reasoning/generalization failure.

## Research Question
Does Talkie's pre-1931 training cutoff make it easier than a matched modern web-trained model to test genuine generalization by reducing contamination-like advantages on knowledge benchmarks?

## Background and Motivation
Prior work shows that modern LLM evaluation is confounded by memorization, benchmark contamination, and the number of times facts appear in pretraining corpora. Talkie provides an unusual natural experiment: it keeps architecture and training scale roughly matched to a modern control while sharply reducing temporal coverage. That setting can support a stronger claim about generalization if we evaluate only historically admissible knowledge and compare performance on original versus contamination-resistant reformulations.

## Hypothesis Decomposition
- H1: On pre-1931-compatible questions, both models can answer some items correctly, but `talkie-web-13b-base` will score higher overall because it has denser modern coverage.
- H2: Reformulating questions to reduce benchmark-template cues will reduce the modern control's accuracy more than Talkie's.
- H3: A smaller reformulation drop for Talkie implies that a larger fraction of its retained performance reflects robust abstraction from sparse evidence rather than benchmark-specific familiarity.
- H4: On post-1930 control items, Talkie will underperform sharply; these failures should not be interpreted as lack of generalization.

Independent variables:
- Model: `talkie-1930-13b-base` vs `talkie-web-13b-base`
- Condition: original MCQ vs reformulated open-ended question
- Time compatibility: pre-1931-compatible vs post-1930 control

Dependent variables:
- Exact-match / correctness
- Accuracy by condition
- Per-item delta between original and reformulated conditions
- Error categories from sampled manual review

Alternative explanations:
- Talkie may simply be weaker overall, making drop sizes hard to compare.
- Reformulations may change difficulty, not just contamination resistance.
- Differences may come from corpus-domain mismatch rather than temporal isolation alone.

## Proposed Methodology

### Approach
Use a paired evaluation protocol on a small but carefully filtered subset of MMLU. GPT-5 will be used for three bounded tasks: screening whether a question is answerable using pre-1931 knowledge, reformulating historically admissible questions into contamination-resistant open-ended variants, and grading open-ended model answers against the gold choice. The target models under study will be the two real Talkie base models run locally on GPU.

### Experimental Steps
1. Verify environment, GPU, and dependency state.
   Rationale: reproducibility and feasibility before long-running inference.
2. Load the local MMLU copy and sample candidate subjects likely to contain historically stable knowledge.
   Rationale: reduce obvious post-1930 contamination of the evaluation set.
3. Use GPT-5 to classify candidate items as `pre_1931_answerable`, `post_1930_required`, or `ambiguous`.
   Rationale: create historically meaningful positive and negative control subsets.
4. Use GPT-5 to reformulate the pre-1931 items into open-ended variants that preserve the target knowledge while avoiding direct reuse of answer options.
   Rationale: weaken benchmark-template memorization effects.
5. Run `talkie-1930-13b-base` and `talkie-web-13b-base` on both original and reformulated items.
   Rationale: main model comparison under matched architecture/training budget.
6. Grade reformulated responses with GPT-5 using the original gold answer and the model response.
   Rationale: open-ended outputs need consistent adjudication.
7. Compute descriptive statistics, paired tests, effect sizes, and plots.
   Rationale: test whether reformulation sensitivity differs by model.
8. Review sampled failures and document limitations.
   Rationale: avoid overclaiming from small-scale quantitative results alone.

### Baselines
- `talkie-web-13b-base` as the matched modern baseline.
- Original MMLU wording as the memorization-favorable condition.
- Post-1930 control items as a negative control for cutoff-limited knowledge.

### Evaluation Metrics
- Accuracy on original MCQ items.
- Accuracy on reformulated open-ended items.
- Accuracy drop: original minus reformulated, computed per model.
- Paired win/loss counts on items where the two conditions disagree.
- Subject-level and item-level summaries.

### Statistical Analysis Plan
- Primary test: two-proportion z-test for overall accuracy differences between models and conditions.
- Paired comparison: McNemar test or exact binomial sign test on per-item condition changes when applicable.
- Effect size: Cohen's h for accuracy differences and simple delta magnitudes.
- Confidence intervals: bootstrap 95% CIs for accuracies and drops.
- Significance level: `alpha = 0.05`, with Holm correction if multiple paired comparisons are reported together.

## Expected Outcomes
Results supporting the hypothesis:
- Talkie shows a smaller original-to-reformulated drop than the matched web model on pre-1931-compatible questions.
- The web model's advantage is larger on original MCQ wording than on reformulated items.
- Post-1930 controls show the expected knowledge-boundary failure pattern for Talkie.

Results weakening the hypothesis:
- Talkie collapses equally or more under reformulation.
- The modern control shows no extra sensitivity to original benchmark wording.
- GPT-5 screening cannot produce a stable historically admissible subset.

## Timeline and Milestones
1. Resource review and planning: complete first.
2. Environment and script setup: immediate next step.
3. Dataset curation and GPT-5 screening: short bounded batch.
4. Talkie model download and inference: primary runtime cost.
5. Analysis, figures, and reporting: final stage after results land.

## Potential Challenges
- Model download size and first-run latency may dominate runtime.
- Some MMLU questions may be hard to classify cleanly by historical answerability.
- Reformulations may inadvertently alter difficulty.
- Open-ended grading introduces another LLM judgment step.

Mitigations:
- Use small validated subsets first, then scale modestly.
- Save every intermediate artifact for auditability.
- Keep the reformulation prompt conservative and verify a sample manually.
- Report uncertainty and limitations explicitly.

## Success Criteria
- A reproducible pipeline exists in `src/` and writes all outputs to `results/`.
- Both Talkie models are run on the same curated subset.
- Quantitative results include at least one direct test of reformulation sensitivity.
- The report clearly distinguishes missing knowledge from generalization failure.
