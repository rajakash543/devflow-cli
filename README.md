# devflow-cli

A lightweight, zero-dependency Python CLI utility designed to streamline daily engineering workflows, environment diagnostics, `.env` validation, and workspace cleanup.

## Features

- **`devflow doctor`**: Inspects Python runtime details and verifies availability of common developer tools (`git`, `docker`, `node`, `pytest`, `ruff`).
- **`devflow env-check`**: Compares `.env` against `.env.example` in local or CI/CD pipelines to catch missing environment variables before deployment.
- **`devflow clean`**: Safely removes Python and build cache artifacts (`__pycache__`, `.pytest_cache`, `dist`, `build`, `*.egg-info`) with `--dry-run` support.

## Installation

```bash
pip install .