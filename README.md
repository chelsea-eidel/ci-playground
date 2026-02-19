# ci-playground

A tiny Python CLI you can drop into CI to run **preflight checks** and emit machine-readable output.

What it checks:
- Python runtime details
- Basic network reachability + latency for one or more URLs
- Required environment variables
- Optional file existence checks

Outputs:
- Human-friendly text summary
- JSON (for CI artifacts)
- Optional JUnit XML (so CI can display failures nicely)

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
ci-preflight --url https://example.com --require-env CI