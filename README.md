# Evaluating LLM Accuracy on PMP Certification Questions: A Benchmark Study

## Overview

This repository contains the supplementary material for the research paper
**"Evaluating LLM Accuracy on PMP Certification Questions: A Benchmark Study"**
submitted to **SOFTCOM 2026 — International Conference on Software,
Telecommunications and Computer Networks**.

The study benchmarks the ability of Large Language Models to answer
**Project Management Professional (PMP)** certification-style questions
aligned with the PMI Examination Content Outline (ECO). Questions span the
three ECO domains (**People**, **Process**, **Business Environment**) and
three delivery approaches (**Predictive**, **Agile**, **Hybrid**), at three
difficulty levels (**easy**, **medium**, **hard**).

---

## Research Questions

1. **RQ1** — How accurately does an LLM answer PMP certification questions
   overall?
2. **RQ2** — Does accuracy vary significantly across ECO domains (People,
   Process, Business Environment)?
3. **RQ3** — Does accuracy differ between delivery approaches (Predictive,
   Agile, Hybrid)?
4. **RQ4** — How does question difficulty affect LLM accuracy?

---

## Methodology

### Dataset

- **Input**: `pmp_modern_eco_dataset_5000.csv` — 5 000 synthetic
  multiple-choice questions generated to match the PMP ECO distribution.
- **Splits**: `train` / `validation` / `test` for reproducible evaluation.
- Each question includes four options (A–D), a ground-truth answer, domain,
  approach, difficulty, and an official explanation.

### Model & Prompt

- **Model**: `gpt-5.4-mini` (OpenAI Responses API)
- **Prompt strategy**: Single prompt template (`src/prompts/prompt1.txt`)
  instructing the model to answer as a PMP expert, returning structured JSON
  with `CorrectOption`, `brief_explanation`, and `reference`.
- **Concurrency**: Up to 10 parallel async API calls with exponential-backoff
  retry on rate-limit errors.

### Evaluation

- A response is **correct** when `llm_CorrectOption == correct_answer`
  (case-insensitive, stripped).
- Rows where `llm_error` is non-empty are excluded from accuracy metrics.
- Full analysis is available in `notebooks/analysis.ipynb`.

---

## Repository Structure

```
softcomLLMPMP2026/
├── README.md                    # This file
├── DATA_README.md               # Detailed data documentation
├── LICENSE                      # MIT License
├── CITATION.cff                 # Citation metadata
├── pyproject.toml               # Python project & dependency declaration (uv)
├── uv.lock                      # Locked dependency versions
├── .gitignore
├── src/
│   ├── .env.example             # Environment variable template
│   ├── .env                     # Local secrets (not committed)
│   ├── prompts/
│   │   └── prompt1.txt          # Prompt template used for evaluation
│   ├── data/
│   │   ├── pmp_modern_eco_dataset_5000.csv   # Full benchmark dataset
│   │   └── pmp_results*.csv                  # Evaluation output files
│   └── scripts/
│       ├── formater.py          # Prompt loader and formatter
│       ├── llm_client.py        # Async OpenAI client with retry logic
│       └── main.py              # Evaluation entry point
├── notebooks/
│   ├── analysis.ipynb           # Full analysis notebook (12 sections)
│   ├── accuracy_summary.csv     # Summary table (generated)
│   └── fig_*.png                # Generated figures (generated)
└── main.py                      # Project root entry point
```

---

## Setup & Reproduction

### Prerequisites

- Python ≥ 3.12
- [uv](https://github.com/astral-sh/uv) package manager
- OpenAI API key with access to `gpt-4.1-mini`

### 1. Clone the repository

```bash
git clone https://github.com/Ilusinusmate/softcomLLMPMP2026
cd softcomLLMPMP2026
```

### 2. Install dependencies

```bash
uv sync
```

> All dependencies (including `matplotlib`, `seaborn`, `jupyter`) are declared
> in `pyproject.toml` and pinned in `uv.lock`.

### 3. Configure the API key

```bash
cp src/.env.example src/.env
# Edit src/.env and set your OpenAI API key:
# API_KEY=sk-...
```

### 4. Run the evaluation

Evaluate the first N questions (default: all 5 000):

```bash
uv run python -c "from src.scripts.main import evaluate; evaluate(save=True)"
```

Limit to a subset for a quick smoke-test:

```bash
uv run python -c "from src.scripts.main import evaluate; evaluate(save=True, limit=50)"
```

Results are saved to `src/data/pmp_results_<TIMESTAMP>.csv`.

### 5. Retry failed rows

If some rows ended up with `llm_error`, retry them without re-running the
entire batch:

```bash
uv run python -c "
from src.scripts.main import retry_errors
retry_errors('src/data/pmp_results_<TIMESTAMP>.csv', save=True)
"
```

### 6. Analyse results

Launch the analysis notebook:

```bash
uv run jupyter notebook notebooks/analysis.ipynb
```

Or execute it non-interactively to regenerate all figures:

```bash
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/analysis.ipynb
```

---

## Data Description

See [DATA_README.md](DATA_README.md) for the full column dictionary, output
file schema, and description of generated artefacts.

---

## Key Results

> Results below correspond to the sample evaluation run included in
> `src/data/pmp_results.csv` (50 questions). Full results will be reported in
> the paper.

- **Overall accuracy**: see `notebooks/accuracy_summary.csv`
- **Best domain**: see `notebooks/fig_accuracy_by_domain.png`
- **Approach breakdown**: see `notebooks/fig_accuracy_by_approach.png`
- **Difficulty trend**: see `notebooks/fig_accuracy_by_difficulty.png`

---

## Visualizations

All figures are generated by `notebooks/analysis.ipynb` and saved to
`notebooks/`:

| File                                | Description                                  |
| ----------------------------------- | -------------------------------------------- |
| `fig_overall_accuracy.png`          | Pie + bar chart of overall correct/incorrect |
| `fig_accuracy_by_domain.png`        | Horizontal bar: accuracy per ECO domain      |
| `fig_accuracy_by_approach.png`      | Bar: accuracy per delivery approach          |
| `fig_accuracy_by_difficulty.png`    | Bar: accuracy per difficulty level           |
| `fig_accuracy_by_split.png`         | Bar: accuracy per dataset split              |
| `fig_heatmap_domain_approach.png`   | Heatmap: domain × approach                   |
| `fig_heatmap_domain_difficulty.png` | Heatmap: domain × difficulty                 |
| `fig_option_distribution.png`       | Ground truth vs. LLM option frequency        |
| `fig_dataset_composition.png`       | Dataset composition overview                 |
| `fig_error_analysis.png`            | Wrong-answer breakdown per dimension         |

---

## Contributing

This is a research repository. Contributions are welcome:

1. **Issues** — bug reports or questions about the data/code.
2. **Discussions** — research-related questions.
3. **Pull Requests** — improvements to scripts or analysis.

---

## Citation

If you use this code or dataset in your work, please cite:

```bibtex
@inproceedings{softcomLLMPMP2026,
  title     = {Evaluating LLM Accuracy on PMP Certification Questions: A Benchmark Study},
  author    = {João Gabriel Salvador Paiva and Danyllo Wagner Albuquerque, Angelo Perkusich and Pedro Ivo Leite},
  booktitle = {SOFTCOM 2026 -- International Conference on Software, Telecommunications and Computer Networks},
  year      = {2026},
  doi       = {PLACEHOLDER_DOI},
  url       = {https://github.com/Ilusinusmate/softcomLLMPMP2026}
}
```

See [CITATION.cff](CITATION.cff) for full citation metadata.

---

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.

---

## Authors

- **[João Gabriel Salvador Paiva](https://orcid.org/0009-0008-5558-429X)**
  — UFCG · joao.gabriel.salvador.paiva@ccc.ufcg.edu.br
- **[Danyllo Wagner Albuquerque](https://orcid.org/0000-0001-5515-7812)**
  — UFCG
- **[Angelo Perkusich](https://orcid.org/0000-0002-7377-1258)**
  — UFCG
- **[Pedro Ivo Leite](https://orcid.org/0000-0002-6185-0290)**
  — UFCG

---

## Acknowledgments

- PMI for the PMP Examination Content Outline and reference materials
- OpenAI for API access
- SOFTCOM 2026 program committee

---

## Disclaimer

This research is conducted for academic purposes. The benchmark dataset is
**synthetic** and does not contain real PMP exam questions. Results reflect
model performance at the time of the study and may not generalise to other
models or exam versions.

---

**Keywords**: Large Language Models, PMP Certification, Project Management
Professional, PMBOK Guide 7th Edition, LLM Evaluation, Benchmark, Artificial
Intelligence, Natural Language Processing, Empirical Study
