# Evaluation artifacts

## `headline_metrics_thesis.csv`

Anonymized **headline metrics** transcribed from the thesis abstract so the repository carries a stable, citable summary aligned with the dissertation text. Values are **not** raw experiment logs; full tables and statistics appear in the thesis document.

Columns:

- `metric` — Name of the reported quantity.
- `value_or_range` — Point estimate or range as stated in the abstract.
- `comparison` — What the metric is relative to (e.g. Airflow baseline).
- `notes` — Scope (e.g. module-level detection vs system-level outcomes).

To reproduce a full environment snapshot for your own runs, see [Reproducibility (thesis-oriented)](../../docs/getting_started.md#reproducibility-thesis-oriented) in the getting started guide.
