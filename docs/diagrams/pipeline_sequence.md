# Instrumented ETL pipeline (high level)

![Instrumented ETL pipeline](generated/pipeline_sequence.svg)

Sequence-style view of an instrumented run: extract through validation, with hooks for monitoring and self-healing decisions.

**Related modules**

- `core/modular_framework.py`, `core/orchestrator.py`
- `pipeline/` subpackages (anomaly, compliance, rl, utils)
- `enterprise/monitoring/observability.py`
