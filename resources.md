# Resources Catalog

## Summary

This document catalogs the papers, datasets, and code resources gathered for the research question "Is it easier to test if Talkie generalizes?"

## Papers

Total papers downloaded: 10

| Title | Authors | Year | File | Key Info |
|------|---------|------|------|----------|
| A Taxonomy for Data Contamination in Large Language Models | Palavalli et al. | 2024 | `papers/2407.08716_taxonomy_data_contamination_llms.pdf` | Formal contamination taxonomy |
| Benchmark Data Contamination of Large Language Models: A Survey | Xu et al. | 2024 | `papers/2406.04244_benchmark_data_contamination_survey.pdf` | Survey of detection and mitigation |
| How Much are Large Language Models Contaminated? | LLMSanitize authors | 2024 | `papers/2404.00699_llmsanitize_contamination_survey.pdf` | Survey plus tooling angle |
| Large Language Models Struggle to Learn Long-Tail Knowledge | Kandpal et al. | 2023 | `papers/2211.08411_long_tail_knowledge.pdf` | Sparse support strongly affects accuracy |
| TemporalWiki | Jang et al. | 2022 | `papers/2204.14211_temporalwiki.pdf` | Temporal update benchmark |
| Set the Clock | Set the Clock authors | 2024 | `papers/2402.16797_set_the_clock.pdf` | Temporal alignment vs cutoff |
| FreshLLMs | FreshLLMs authors | 2023 | `papers/2310.03214_freshllms_freshqa.pdf` | FreshQA benchmark and freshness evaluation |
| Quantifying Memorization Across Neural Language Models | Carlini et al. | 2023 | `papers/2202.07646_quantifying_memorization.pdf` | Memorization scaling laws |
| Extracting Training Data from Large Language Models | Carlini et al. | 2021 | `papers/2012.07805_extracting_training_data.pdf` | Foundational training-data extraction attack |
| Large Language Models Could Be Rote Learners | Xu et al. | 2025 | `papers/2504.08300_rote_learners.pdf` | Reformulation-based disentangling of rote vs capability |

See `papers/README.md` for more detail.

## Datasets

Total datasets downloaded: 3

| Name | Source | Size | Task | Location | Notes |
|------|--------|------|------|----------|-------|
| MMLU | Hugging Face `cais/mmlu` | 14,042 test examples, 57 subjects | Broad knowledge MCQ evaluation | `datasets/mmlu/data` | Useful baseline, contamination-prone |
| FreshQA | FreshLLMs sheet export | 602 rows after preamble | Dynamic factual QA / false-premise handling | `datasets/freshqa/` | Good for freshness, but post-1930 failures need careful interpretation |
| TemporalWiki Probes | Hugging Face asset | 620 KB zip; 1,776 rows in one changed split | Temporal knowledge evaluation | `datasets/temporalwiki_probes/` | Best temporal methodology resource |

See `datasets/README.md` for download and loading instructions.

## Code Repositories

Total repositories cloned: 4

| Name | URL | Purpose | Location | Notes |
|------|-----|---------|----------|-------|
| talkie | `github.com/talkie-lm/talkie` | Talkie model inference library | `code/talkie/` | Primary target model and matched modern control |
| freshqa | `github.com/freshllms/freshqa` | FreshQA benchmark docs and evaluation workflow | `code/freshqa/` | Mostly spreadsheet/notebook driven |
| temporalwiki | `github.com/joeljang/temporalwiki` | Temporal benchmark code | `code/temporalwiki/` | Older dependency stack |
| lm-evaluation-harness | `github.com/EleutherAI/lm-evaluation-harness` | Standardized LLM evaluation framework | `code/lm-evaluation-harness/` | Best baseline harness for MMLU and related tasks |

See `code/README.md` for detailed notes.

## Resource Gathering Notes

### Search Strategy

The collection used a contamination-first search strategy:
- Start with memorization and contamination papers to understand what "generalization" would need to rule out.
- Add temporal and freshness benchmarks to operationalize cutoff-sensitive evaluation.
- Clone the target-model repo (`talkie`) plus benchmark/evaluation repos that can support downstream experiments.

### Selection Criteria

- Direct relevance to contamination, memorization, temporal cutoff, or sparse-support knowledge
- Practical availability of code or datasets
- Preference for resources that could be used immediately by the experiment runner

### Challenges Encountered

- The local `paper-finder` backend did not respond, so manual search was required.
- FreshQA is maintained as an evolving spreadsheet rather than a clean packaged dataset.
- TemporalWiki code targets an older PyTorch/transformers stack, so direct execution likely needs a separate compatibility env.
- Talkie itself was not executed here because model downloads and GPU requirements are substantial.

### Gaps and Workarounds

- No benchmark in the gathered set is purpose-built for a 1930 cutoff.
- Workaround: use the matched `talkie-web` control plus contamination-resistant benchmark variants and temporal/freshness splits.
- FreshQA is not ideal as a direct "generalization" test for Talkie, but it is still useful to separate false-premise handling from stale-fact failure.

## Recommendations for Experiment Design

1. **Primary dataset(s)**: Use MMLU for a broad baseline and pair it with reformulation-based contamination checks; use TemporalWiki probes for temporal methodology; use FreshQA selectively for stale-knowledge and false-premise analysis.
2. **Baseline methods**: Compare `talkie-1930-13b-base` against `talkie-web-13b-base`; optionally add benchmark reformulation inspired by TrinEval.
3. **Evaluation metrics**: Accuracy, category-wise accuracy, and paired original-vs-reformulated deltas.
4. **Code to adapt/reuse**: Use `code/talkie/` for inference, `code/lm-evaluation-harness/` for standard tasks, and `code/freshqa/` / `code/temporalwiki/` for benchmark-specific procedures.
