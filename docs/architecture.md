# System Architecture

The system follows a 6-layer modular architecture:

1. **Data Ingestion** - Kafka + NiFi (where deployed)
2. **Schema Drift Detection** - LLM + Fallback validators
3. **Anomaly Detection** - Isolation Forests, Autoencoders
4. **RL Optimizer** - PPO-based retry, job selection
5. **Compliance** - OPA policies + Vault for secrets
6. **Self-Healing Orchestrator** - Coordinated fallback/recovery

Each layer can be toggled or extended.

## Diagrams

- [MAPE-K control loop](diagrams/mape_k_loop.md)
- [System layers](diagrams/system_layers.md)

## Thesis alignment

See [THESIS_CODE_MAP.md](THESIS_CODE_MAP.md) for how dissertation chapters map to folders and modules.
