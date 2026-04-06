# Recovery, safety, and knowledge (thesis contributions)

![Recovery and safety](generated/recovery_safety.svg)

The thesis highlights **quarantine**, **idempotent recovery actions**, and **rollback** as part of a practical self-healing architecture. This diagram is a conceptual map to the implementation areas (not a one-to-one class diagram).

**Primary code locations**

- `pipeline/utils/fallback_manager.py`
- `core/self_healing.py`, `core/orchestrator.py`
- `pipeline/compliance/opa_policy_handler.py`
- `pipeline/trust/trust_score_calculator.py`
- `enterprise/reliability/high_availability.py`
