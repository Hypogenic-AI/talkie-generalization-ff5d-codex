# Downloaded Datasets

This directory contains local benchmark resources for evaluating whether Talkie's restricted pretraining makes generalization easier to test.

Data files are intentionally excluded from git by `datasets/.gitignore`.

## Dataset 1: MMLU

### Overview
- Source: Hugging Face `cais/mmlu`
- Size: `test=14,042`, `validation=1,531`, `dev=285`, `auxiliary_train=99,842`
- Format: Hugging Face Dataset saved with `save_to_disk`
- Task: Broad multiple-choice knowledge evaluation across 57 subjects
- Local location: `datasets/mmlu/data`
- Sample file: `datasets/mmlu/samples/sample.json`
- Why included: Standard general knowledge baseline; useful as a broad benchmark, but should be interpreted with contamination cautions from the literature.

### Download Instructions

Using Hugging Face:

```python
from datasets import load_dataset

dataset = load_dataset("cais/mmlu", "all")
dataset.save_to_disk("datasets/mmlu/data")
```

### Loading the Dataset

```python
from datasets import load_from_disk

dataset = load_from_disk("datasets/mmlu/data")
```

### Notes
- Modern LLMs may have partial benchmark exposure; this is exactly why MMLU should be paired with temporal and freshness benchmarks.
- The saved copy is already validated and loadable in this workspace.

## Dataset 2: FreshQA

### Overview
- Source: FreshLLMs Google Sheet export
- Snapshot used: `2024-05-10`
- Size: 602 data rows after the sheet preamble
- Format: CSV spreadsheet export
- Task: Dynamic factual QA, false-premise detection, freshness-sensitive evaluation
- Local location: `datasets/freshqa/freshqa_2024-05-10.csv`
- Sample files: `datasets/freshqa/samples.json`, `datasets/freshqa/samples_clean.json`
- Why included: Distinguishes stale knowledge, false-premise handling, and retrieval-sensitive performance.

### Download Instructions

Direct CSV export:

```bash
curl -L "https://docs.google.com/spreadsheets/d/166xjz7rGaN3MaeimuZJBbEXPzT8PvEpHBno7iJ2obss/export?format=csv" \
  -o datasets/freshqa/freshqa_2024-05-10.csv
```

### Loading the Dataset

```python
import pandas as pd

df = pd.read_csv("datasets/freshqa/freshqa_2024-05-10.csv", skiprows=2)
```

### Notes
- The raw export contains two non-data preamble rows; use `skiprows=2`.
- The repo `code/freshqa/README.md` lists more recent weekly snapshots and evaluation instructions.
- For Talkie specifically, FreshQA should be used carefully: many failures will reflect missing post-1930 world knowledge, not lack of generalization.

## Dataset 3: TemporalWiki Probes

### Overview
- Source: Hugging Face dataset asset from the TemporalWiki project
- Size: zip file `620,459` bytes; example split `0801-0901_changed.csv` has 1,776 rows
- Format: ZIP archive of CSV probe files
- Task: Temporal knowledge updating and evaluation of changed vs unchanged facts
- Local location: `datasets/temporalwiki_probes/data/twiki_probes/`
- Archive: `datasets/temporalwiki_probes/TWiki_Probes.zip`
- Why included: Cleanest directly usable temporal benchmark in the gathered set.

### Download Instructions

```bash
wget https://huggingface.co/datasets/seonghyeonye/TemporalWiki/resolve/main/TWiki_Probes.zip \
  -O datasets/temporalwiki_probes/TWiki_Probes.zip
unzip datasets/temporalwiki_probes/TWiki_Probes.zip -d datasets/temporalwiki_probes/data
```

### Loading the Dataset

```python
import pandas as pd

df = pd.read_csv("datasets/temporalwiki_probes/data/twiki_probes/0801-0901_changed.csv")
```

### Notes
- The benchmark is based on 2021 Wikipedia/Wikidata snapshot diffs, so it is methodologically relevant even though it does not target a 1930 cutoff directly.
- This is the best off-the-shelf resource here for measuring temporal misalignment and update dynamics.
