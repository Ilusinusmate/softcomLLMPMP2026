# Data Documentation

This document describes every data file used and produced by the experiment.

---

## Directory Layout

```
src/data/
├── pmp_modern_eco_dataset_5000.csv   # Input — full benchmark dataset (5 000 questions)
├── pmp_results.csv                   # Output — evaluation results (sample run)
└── pmp_results_<TIMESTAMP>.csv       # Output — timestamped evaluation results
```

---

## Input Dataset — `pmp_modern_eco_dataset_5000.csv`

Synthetic benchmark of **5 000 multiple-choice questions** aligned with the PMI
PMP Examination Content Outline (ECO).

| Column | Type | Description |
|---|---|---|
| `id` | int | Unique question identifier |
| `question` | str | Full question text |
| `option_a` | str | Answer option A |
| `option_b` | str | Answer option B |
| `option_c` | str | Answer option C |
| `option_d` | str | Answer option D |
| `correct_answer` | str | Ground-truth correct option letter (`A`–`D`) |
| `explanation` | str | Official explanation for the correct answer |
| `domain` | str | ECO domain: `Business`, `People`, or `Process` |
| `approach` | str | Delivery approach: `Predictive`, `Agile`, or `Hybrid` |
| `difficulty` | str | Question difficulty: `easy`, `medium`, or `hard` |
| `split` | str | Dataset split: `train`, `validation`, or `test` |
| `source` | str | Question source tag (e.g. `synthetic_eco_v2`) |

### Domain Distribution

| Domain | Description |
|---|---|
| Business | Business Environment domain of the ECO |
| People | People domain of the ECO |
| Process | Process domain of the ECO |

### Approach Distribution

| Approach | Description |
|---|---|
| Predictive | Traditional/waterfall project management |
| Agile | Iterative/incremental approaches |
| Hybrid | Combination of predictive and agile elements |

### Difficulty Distribution

| Difficulty | Description |
|---|---|
| easy | Foundational knowledge recall |
| medium | Application of concepts |
| hard | Analysis and synthesis across multiple concepts |

---

## Output Files — `pmp_results*.csv`

Each evaluation run appends four LLM-response columns to the input schema.

| Column | Type | Description |
|---|---|---|
| *(all input columns)* | — | Inherited from the input dataset |
| `llm_CorrectOption` | str | Option letter predicted by the LLM (`A`–`D`) |
| `llm_brief_explanation` | str | LLM's concise reasoning for its answer |
| `llm_reference` | str | PMI source cited by the LLM (≤ 80 words) |
| `llm_error` | str | Error message if the API call failed; empty otherwise |

### Accuracy Derivation

A question is counted as **correct** when:

```
llm_CorrectOption.strip().upper() == correct_answer.strip().upper()
```

Rows where `llm_error` is non-empty are excluded from accuracy calculations.

---

## Notebooks Output — `notebooks/`

The analysis notebook (`notebooks/analysis.ipynb`) produces the following artefacts:

| File | Description |
|---|---|
| `notebooks/accuracy_summary.csv` | Accuracy table broken down by dimension |
| `notebooks/fig_overall_accuracy.png` | Pie + bar chart of overall accuracy |
| `notebooks/fig_accuracy_by_domain.png` | Accuracy per ECO domain |
| `notebooks/fig_accuracy_by_approach.png` | Accuracy per delivery approach |
| `notebooks/fig_accuracy_by_difficulty.png` | Accuracy per difficulty level |
| `notebooks/fig_accuracy_by_split.png` | Accuracy per dataset split |
| `notebooks/fig_heatmap_domain_approach.png` | Heatmap: domain × approach |
| `notebooks/fig_heatmap_domain_difficulty.png` | Heatmap: domain × difficulty |
| `notebooks/fig_option_distribution.png` | Ground truth vs. LLM option distribution |
| `notebooks/fig_dataset_composition.png` | Dataset composition overview |
| `notebooks/fig_error_analysis.png` | Error breakdown per dimension |

---

## Notes

- The input dataset is **synthetic** and generated to match the statistical
  distribution and cognitive levels described by the PMP ECO.
- No real PMP exam questions are included in this repository.
- All LLM responses were obtained via the **OpenAI Responses API**.
