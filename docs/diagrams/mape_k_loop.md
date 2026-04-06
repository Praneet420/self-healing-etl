# MAPE-K control loop (thesis alignment)

![MAPE-K control loop](generated/mape_k_loop.svg)

The thesis frames recovery as a **closed loop**: observe pipeline state, decide, act, and feed outcomes back. This is the classic **MAPE-K** pattern (Monitor, Analyze, Plan, Execute, Knowledge).

**Implementation pointers**: monitoring hooks and metrics in `enterprise/monitoring/` and pipeline instrumentation; planning and execution in `core/orchestrator.py` and `core/self_healing.py`; persisted knowledge in `data/logs/` and ML artifacts under `ml/`.
