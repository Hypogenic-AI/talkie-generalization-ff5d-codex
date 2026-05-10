# Cloned Repositories

## Repo 1: talkie
- URL: https://github.com/talkie-lm/talkie
- Purpose: Inference library for the Talkie model family, including `talkie-1930-13b-base`, `talkie-1930-13b-it`, and the matched modern control `talkie-web-13b-base`
- Location: `code/talkie/`
- Key files: `README.md`, `pyproject.toml`, `src/talkie/`
- Requirements discovered: Python `>=3.11`, `torch>=2.1.0`, large model download, CUDA GPU with roughly `>=28 GB` VRAM, `~26-50 GB` disk per model
- Notes: This is the primary target repo for downstream experiments. It was not executed here because the model weights are large and GPU-heavy.

## Repo 2: freshqa
- URL: https://github.com/freshllms/freshqa
- Purpose: FreshQA benchmark and FreshEval instructions from the FreshLLMs project
- Location: `code/freshqa/`
- Key files: `README.md`
- Requirements discovered: Primarily spreadsheet- and notebook-based workflow; relies on Google Sheets and optional LLM-based evaluation
- Notes: The repo is lightweight and mostly documents benchmark snapshots and evaluation procedures rather than shipping a self-contained Python package.

## Repo 3: temporalwiki
- URL: https://github.com/joeljang/temporalwiki
- Purpose: Official code for the TemporalWiki benchmark and continual-update experiments
- Location: `code/temporalwiki/`
- Key files: `README.md`, `requirements.txt`, `run.py`, `Datasets.py`, `configs/`
- Requirements discovered: Legacy stack with `transformers==4.12.3`, `pytorch-lightning==1.5.1`, optional CUDA-specific `torch==1.9.0+cu111`, and dataset downloads into a local `data/` directory
- Notes: Useful mainly as a benchmark/methodology reference and for downloading TWiki probes and diffsets. Running it cleanly will likely require a separate compatibility environment.

## Repo 4: lm-evaluation-harness
- URL: https://github.com/EleutherAI/lm-evaluation-harness
- Purpose: Standardized evaluation framework with support for MMLU and many other language-model tasks
- Location: `code/lm-evaluation-harness/`
- Key files: `README.md`, `pyproject.toml`, `lm_eval/tasks/`
- Requirements discovered: Python `>=3.10`; base install is light, with backend extras such as `lm_eval[hf]`, `lm_eval[vllm]`, or `lm_eval[api]`
- Notes: Strong candidate for evaluating `talkie` and `talkie-web` on MMLU, ARC, HellaSwag, and related baselines once the model backend is installed.
