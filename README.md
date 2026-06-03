# CAES-AI Digital Twin

This project builds a progressive research prototype for intelligent operation and maintenance of non-afterburning compressed air energy storage systems.

## Week 1 Scope

Week 1 establishes the minimum engineering loop:

```text
environment
→ variable table
→ normal-operation synthetic data
→ basic plots
→ engineering checks
→ progress report
```

## Quick Start

From the project root:

```powershell
.\.venv\Scripts\python.exe scripts\run_week01_pipeline.py
```

## Key Week 1 Files

| File | Purpose |
| --- | --- |
| `docs/caes_variable_table.md` | CAES monitoring variables and engineering meanings |
| `src/data_generation/generate_week1_normal.py` | Generate 7-day normal-operation synthetic data |
| `data/synthetic/caes_week1_normal.csv` | Generated Week 1 dataset |
| `src/visualization/plot_week1_overview.py` | Generate overview figures |
| `reports/week01_figures/` | Pressure, temperature, power, efficiency plots |
| `notebooks/week01_data_overview.ipynb` | Interactive data overview notebook |
| `reports/week01_progress_report.md` | Week 1 progress report |
| `reports/week01_work_log_and_usage.md` | Work log and usage instructions |

## Verify Environment

```powershell
.\.venv\Scripts\python.exe scripts\verify_environment.py
.\.venv\Scripts\python.exe -m pip check
```

