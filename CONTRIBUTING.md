# Contributing

Thank you for your interest in this project. Because it is tied to academic thesis work, please open a discussion or issue before proposing large or structural changes.

See [docs/REPOSITORY_STRUCTURE.md](docs/REPOSITORY_STRUCTURE.md) for where packages and scripts live.

## Pull requests

1. Fork the repository and create a branch from the default branch.
2. Install dependencies: `pip install -r requirements.txt` (and `requirements-dev.txt` if present).
3. Run demos and tools from the repo root via `python scripts/<name>.py` (see `scripts/README.md`).
4. Run tests: `pytest`.
5. Open a pull request with a clear description of the change and any thesis-related context if relevant.

## Code style

- Follow PEP 8.
- Prefer explicit types and docstrings for public APIs.
- Do not commit secrets or local `.env` files.
