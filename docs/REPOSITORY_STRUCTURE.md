# Repository structure

Top-level layout for navigation, onboarding, and contributor-facing explanations of this codebase.

## Entry points

| Path | Role |
|------|------|
| `run.py` | Lightweight CLI (`etl-cli` via `pip install -e .`) |
| `setup.py` | Package metadata and console script registration |
| `requirements.txt` | Runtime dependencies |
| `Dockerfile` / `docker-compose.yml` | Container images and local stack |
| `scripts/` | Runnable tools (demos, init, deploy, dashboard, validation). **Run from repo root.** |

## Application packages (Python)

| Directory | Purpose |
|-----------|---------|
| `core/` | Orchestration, configuration, modular framework, self-healing core |
| `pipeline/` | Stages: anomaly, compliance, RL scheduling, trust, utils |
| `ml/` | Models, training scripts, drift, RL, LLM-assisted schema logic |
| `enterprise/` | Monitoring, security, reliability |
| `serving/` | API gateway and scoring endpoints |
| `dashboard/` | Streamlit/Dash-style UI modules |
| `integration/` | Platform adapters (e.g. Airflow-oriented hooks) |
| `evaluation/` / `thesis/` | Evaluation harnesses tied to academic experiments |
| `demos/` | Proof-of-concept and showcase scripts |
| `tests/` | Unit, integration, chaos tests |
| `data/` | Raw/processed samples, ingestion helpers, logs used in development |
| `notebooks/` | Exploratory and thesis-adjacent notebooks |
| `research/` | Experimental algorithms and drafts |
| `config/` | YAML and environment-driven settings |
| `infrastructure/` | Compose and Prometheus config for observability backends |
| `policies/` | Rego policies for OPA (compliance hooks; see `policies/README.md`) |
| `documents/` | Generated reports (e.g. AI-assisted outputs) |
| `plugins/` | Optional plugin entry points |
| `academic_tools/` / `ai/` / `docgen/` | Supplementary packages (not required to run the core ETL pipeline) |

## Scripts (`scripts/`)

See [scripts/README.md](../scripts/README.md). All scripts assume the **current working directory is the repository root** so paths like `data/` and `config/` resolve correctly.

## Documentation

| Path | Purpose |
|------|---------|
| `docs/` | Technical documentation (this file, architecture, thesis map) |
| `docs/diagrams/` | Static diagram images and narrative (`generated/*.svg`) |
| `docs/project/` | Timeline and status notes from development |
| `docs/thesis/` | Pointer to the dissertation PDF and abstract alignment |

## Conventions

- **Imports**: Packages `core`, `pipeline`, `ml`, etc. live at repo root; add root to `sys.path` in `scripts/` (handled for you).
- **Secrets**: Use `.env` (never commit); see `.env.example`.
- **Logs**: Default under `logs/` and `data/logs/` depending on component.
