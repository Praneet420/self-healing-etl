# Scripts

Runnable entry points. **Run from the repository root** (e.g. `python scripts/demo.py`).

| Script | Description |
|--------|-------------|
| `initialize_project.py` | Creates dirs, configs, optional venv hints |
| `start_pipeline.py` | Run pipeline and/or dashboard modes |
| `run_enhanced_pipeline.py` | Full enhanced runner (thesis benchmarks / modes) |
| `demo.py` | Cross-platform stack demo |
| `demo_windows.py` | Windows-oriented demo path |
| `dashboard_streamlit.py` | Streamlit dashboard |
| `deploy.py` | Deployment automation |
| `validate_system.py` | Import and sanity checks |
| `test_system.py` | Lightweight functionality test |
| `quick_setup.py` | Installs essentials and runs validation |
| `auto_setup.py` | Broader automated setup |

## Windows helpers

Batch files in `scripts/windows/` change to the repo root then invoke Python.

## Path behaviour

Scripts insert the **repository root** on `sys.path` so imports like `from pipeline...` work; `pip install -e .` is still recommended for development.
