# Self-Healing ETL Pipeline

The pipeline is designed to detect, correct, and recover from:

- Schema Drift (CodeT5 + rule-based)
- Anomalies (LSTM, Prophet, Autoencoders)
- Failure Patterns (via RL agent)

Modules:

- `schema_history.py`
- `adaptive_analyzer.py`
- `scheduler_agent.py`
- `fallback_manager.py`
