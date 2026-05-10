# talkie-generalization-ff5d-codex

This workspace tests whether Talkie's pre-1931 training cutoff makes generalization easier to evaluate than in a matched modern web-trained control. The final experiment compares `talkie-1930-13b-base` and `talkie-web-13b-base` on a GPT-5-curated MMLU subset with 32 pre-1931 items, paraphrased variants of those items, and 16 post-1930 controls.

Key findings:
- Talkie did not show a reformulation-robustness advantage on the pre-1931 subset.
- Pre-1931 accuracy was `25.0%` for Talkie on both original and reformulated items.
- The matched web model scored `37.5%` on originals and `40.6%` on reformulations.
- The post-1930 control set was weaker than intended: Talkie still scored `31.3%`, so the negative control did not cleanly isolate missing knowledge.
- A deterministic smoke rerun of the 1930 model produced byte-identical JSONL outputs.

Full report: [REPORT.md](/workspaces/talkie-generalization-ff5d-codex/REPORT.md)

Reproduce:
```bash
source .venv/bin/activate
python -m research_workspace.curate_benchmark --output-path results/curation/curated_mmlu.jsonl
python -m research_workspace.talkie_eval --curated-path results/curation/curated_mmlu.jsonl --output-path results/model_outputs/talkie_results.jsonl --models talkie-1930-13b-base talkie-web-13b-base --device cuda:0 --cache-dir artifacts/hf_cache
python -m research_workspace.analyze_results --curated-path results/curation/curated_mmlu.jsonl --results-path results/model_outputs/talkie_results.jsonl
```

Important files:
- [planning.md](/workspaces/talkie-generalization-ff5d-codex/planning.md)
- [REPORT.md](/workspaces/talkie-generalization-ff5d-codex/REPORT.md)
- [results/curation/curated_mmlu.jsonl](/workspaces/talkie-generalization-ff5d-codex/results/curation/curated_mmlu.jsonl)
- [results/model_outputs/talkie_results.jsonl](/workspaces/talkie-generalization-ff5d-codex/results/model_outputs/talkie_results.jsonl)
- [results/analysis/summary.json](/workspaces/talkie-generalization-ff5d-codex/results/analysis/summary.json)
- [figures/accuracy_by_condition.png](/workspaces/talkie-generalization-ff5d-codex/figures/accuracy_by_condition.png)

Code layout:
- [src/research_workspace/curate_benchmark.py](/workspaces/talkie-generalization-ff5d-codex/src/research_workspace/curate_benchmark.py)
- [src/research_workspace/talkie_eval.py](/workspaces/talkie-generalization-ff5d-codex/src/research_workspace/talkie_eval.py)
- [src/research_workspace/analyze_results.py](/workspaces/talkie-generalization-ff5d-codex/src/research_workspace/analyze_results.py)
