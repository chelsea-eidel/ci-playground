# ci-playground

`ci-preflight` is a lightweight Python CLI designed to run deterministic preflight checks at the start of a CI/CD job.

It helps surface common environment and network misconfigurations early, reducing avoidable pipeline failures.

## What it checks

- Python runtime details (version + platform metadata)
- Basic network reachability + latency for one or more URLs
- Required environment variables
- Optional file existence checks

## Outputs

- Human-readable summary
- Structured JSON (for CI artifacts)
- Optional JUnit XML (so CI systems can render failures cleanly)

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
ci-preflight --require-env PATH --url https://example.com --print-json --junit out/junit.xml
```

## Why 
In distributed build environments, small configuration or networking issues can cause avoidable pipeline failures. This tool provides a lightweight, deterministic preflight check to surface those issues early.

## TODO
- Config file support (YAML-based check definitions)
- Optional retry for transient network checks
