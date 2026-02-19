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
ci-preflight --require-env PATH --url https://example.com --print-json --junit out/junit.xml

## Why

In distributed build environments, small configuration or networking issues can cause avoidable pipeline failures. This tool provides a lightweight, deterministic preflight check to surface those issues early.