# Downloaded Papers

This directory contains the papers gathered for the question: "Is it easier to test if Talkie generalizes?"

Chunked PDFs for detailed reading are in `papers/pages/`.

1. [A Taxonomy for Data Contamination in Large Language Models](2407.08716_taxonomy_data_contamination_llms.pdf)
   - Authors: Medha Palavalli, Amanda Bertsch, Matthew R. Gormley
   - Year: 2024
   - Source: arXiv 2407.08716
   - Why relevant: Formalizes contamination types and clarifies which benchmark gains can come from leakage rather than genuine generalization.

2. [Benchmark Data Contamination of Large Language Models: A Survey](2406.04244_benchmark_data_contamination_survey.pdf)
   - Authors: Cheng Xu, Shuhao Guan, Derek Greene, M-Tahar Kechadi
   - Year: 2024
   - Source: arXiv 2406.04244
   - Why relevant: Broad survey of contamination detection and mitigation methods; useful for framing evaluation risks around modern benchmarks.

3. [How Much are Large Language Models Contaminated? A Comprehensive Survey and the LLMSanitize Library](2404.00699_llmsanitize_contamination_survey.pdf)
   - Authors: LLMSanitize authors
   - Year: 2024
   - Source: arXiv 2404.00699
   - Why relevant: Complements the taxonomy/survey papers with a practical decontamination toolkit perspective.

4. [Large Language Models Struggle to Learn Long-Tail Knowledge](2211.08411_long_tail_knowledge.pdf)
   - Authors: Nikhil Kandpal, Haikang Deng, Adam Roberts, Eric Wallace, Colin Raffel
   - Year: 2023
   - Source: arXiv 2211.08411
   - Why relevant: Directly supports the hypothesis that sparse support in pretraining data exposes limits of memorization and makes true generalization easier to isolate.

5. [TemporalWiki: A Lifelong Benchmark for Training and Evaluating Ever-Evolving Language Models](2204.14211_temporalwiki.pdf)
   - Authors: Joel Jang, Seonghyeon Ye, Changho Lee, Sohee Yang, Joongbo Shin, Janghoon Han, Gyeonghun Kim, Minjoon Seo
   - Year: 2022
   - Source: arXiv 2204.14211
   - Why relevant: Provides a clean temporal-update benchmark and codebase for separating retained, updated, and new knowledge.

6. [Set the Clock: Temporal Alignment of Pretrained Language Models](2402.16797_set_the_clock.pdf)
   - Authors: Set the Clock authors
   - Year: 2024
   - Source: arXiv 2402.16797
   - Why relevant: Focuses on temporal alignment and how model knowledge relates to stated cutoff dates.

7. [FreshLLMs: Refreshing Large Language Models with Search Engine Augmentation](2310.03214_freshllms_freshqa.pdf)
   - Authors: FreshLLMs authors
   - Year: 2023
   - Source: arXiv 2310.03214
   - Why relevant: Introduces FreshQA, a dynamic benchmark for freshness and false-premise handling, useful for distinguishing missing knowledge from reasoning failure.

8. [Quantifying Memorization Across Neural Language Models](2202.07646_quantifying_memorization.pdf)
   - Authors: Nicholas Carlini, Daphne Ippolito, Matthew Jagielski, Katherine Lee, Florian Tramer, Chiyuan Zhang
   - Year: 2023
   - Source: arXiv 2202.07646
   - Why relevant: Gives concrete scaling laws for memorization and motivates why contamination risk rises in larger, modern models.

9. [Extracting Training Data from Large Language Models](2012.07805_extracting_training_data.pdf)
   - Authors: Nicholas Carlini et al.
   - Year: 2021
   - Source: arXiv 2012.07805
   - Why relevant: Foundational evidence that large language models can emit memorized training data, even from single documents.

10. [Large Language Models Could Be Rote Learners](2504.08300_rote_learners.pdf)
    - Authors: Yuyang Xu et al.
    - Year: 2025
    - Source: arXiv 2504.08300
    - Why relevant: Recent work explicitly disentangling rote memorization from capability on MCQ benchmarks using reformulation.
