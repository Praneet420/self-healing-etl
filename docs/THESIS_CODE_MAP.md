# Thesis-to-code alignment

This maps **AI-Driven Self-Healing ETL Pipelines for Scalable Data Processing** (M.Sc. thesis, SRH Hochschule Heidelberg, 2025) to concrete locations in the repository.

## Core contributions (from abstract)

| Thesis concept | Code / docs |
|----------------|-------------|
| MAPE-K-style control loop (monitor, analyze, plan, execute, knowledge) | `core/orchestrator.py`, `core/self_healing.py`, `core/modular_framework.py`; diagram: [diagrams/mape_k_loop.md](diagrams/mape_k_loop.md) |
| Fault detection (module-level metrics, F1, precision) | `pipeline/anomaly/`, `ml/anomaly_detection.py`, `ml/schema_drift.py` |
| Recovery / rollback / safety | `pipeline/utils/fallback_manager.py`, `enterprise/reliability/`, `pipeline/compliance/` |
| Comparative evaluation vs Airflow / NiFi (baselines) | `integration/platform_adapters.py` (Airflow-oriented), `dashboard/pages/benchmarking.py`, `evaluation/`, `demos/comprehensive_poc.py`; see [BASELINES.md](BASELINES.md) |
| Throughput, MTTR, ARS-style operational metrics | `evaluation/research_evaluation_framework.py`, `thesis/evaluation_framework.py`, `tests/`; headline summary CSV: [evaluation/artifacts/headline_metrics_thesis.csv](../evaluation/artifacts/headline_metrics_thesis.csv) |
| Fault injection and stress scenarios | `tests/chaos_tests/`, `data/simulated_faults/` |

## Architecture chapters vs folders

| Thesis layer (conceptual) | Repository home |
|---------------------------|-----------------|
| Ingestion and instrumented ETL | `data/ingestion/`, `pipeline/` |
| Monitoring and telemetry | `enterprise/monitoring/`, `data/logs/` |
| Fault detection engine | `pipeline/anomaly/`, `ml/` |
| Decision and orchestration | `core/orchestrator.py`, `pipeline/rl/` |
| Recovery executor | `pipeline/utils/fallback_manager.py`, `core/self_healing.py` |
| Validator / knowledge loop | `pipeline/compliance/`, `pipeline/trust/`, `documents/ai_generated/` |

## Abstract headline numbers (thesis PDF vs repository)

The numbers below are stated in the thesis abstract (September 2025 submission). They are mirrored in `evaluation/artifacts/headline_metrics_thesis.csv` for quick navigation and reproducibility packaging.

| Claim (abstract) | CSV / artifact |
|------------------|----------------|
| Throughput improvement vs Apache Airflow (~48.5%) | `metric=throughput_improvement_vs_airflow` |
| Throughput improvement vs Apache NiFi (22–28%) | `metric=throughput_improvement_vs_nifi` |
| MTTR reduction vs Airflow (~40%) | `metric=mttr_reduction_vs_airflow` |
| ARS improvement across fault scenarios (~74% mean) | `metric=ars_improvement_mean_across_faults` |
| Module-level detection F1 ~0.73 | `metric=detection_f1_module_level` |
| Module-level precision ~0.98 | `metric=detection_precision_module_level` |
| Significance for throughput and ARS (p < 0.01) | `metric=significance_throughput_ars` |

**Supervisors (PDF title page):** Prof. Dr. Mehrdad Jalali; Prof. Mehraeen Sina — align with `README.md` Academic Context if you cite the repository alongside the bound thesis.

## Diagrams

| Topic | Diagram |
|-------|---------|
| MAPE-K loop | [diagrams/mape_k_loop.md](diagrams/mape_k_loop.md) |
| System layers | [diagrams/system_layers.md](diagrams/system_layers.md) |
| Comparative evaluation vs Airflow / NiFi | [diagrams/comparative_evaluation.md](diagrams/comparative_evaluation.md) |
| Recovery safety (quarantine, rollback, idempotence) | [diagrams/recovery_safety.md](diagrams/recovery_safety.md) |
| Evaluation metrics flow | [diagrams/evaluation_metrics.md](diagrams/evaluation_metrics.md) |
| Instrumented pipeline sequence | [diagrams/pipeline_sequence.md](diagrams/pipeline_sequence.md) |

## Optional enhancements (not required for thesis validity)

These would strengthen **open-source** presentation and external reproducibility without changing the academic claims:

- **CI**: GitHub Actions running `pytest` on push and on pull requests; optional `ruff` or `black --check`.
- **Pinned dependencies**: `requirements.lock` or `pip-tools` for fully reproducible eval environments (keep `requirements.txt` as the human-friendly baseline).
- **Signed releases**: GitHub Release with the thesis PDF and a short `CHANGELOG` entry for submission milestones.
- **Prometheus**: extend `infrastructure/prometheus/prometheus.yml` with scrape configs for your exporters once endpoints are stable.
