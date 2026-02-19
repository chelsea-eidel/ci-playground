from __future__ import annotations

import argparse
import sys
import time
from typing import List

from .checks import env_vars_check, files_exist_check, python_runtime_check, url_reachability_check
from .models import RunResult
from .reporting import to_pretty_text, write_json, write_junit


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="ci-preflight",
        description="Run small preflight checks (env/files/URL reachability) and emit JSON/JUnit.",
    )
    p.add_argument("--url", action="append", default=[], help="URL to check (repeatable). e.g. --url https://example.com")
    p.add_argument("--timeout", type=float, default=5.0, help="Network timeout in seconds (default: 5)")
    p.add_argument("--method", choices=["HEAD", "GET"], default="HEAD", help="HTTP method for URL checks (default: HEAD)")
    p.add_argument("--require-env", action="append", default=[], help="Required environment variable (repeatable)")
    p.add_argument("--require-file", action="append", default=[], help="Required file path (repeatable)")
    p.add_argument("--json", dest="json_out", help="Write JSON report to a file path")
    p.add_argument("--print-json", action="store_true", help="Print JSON report to stdout")
    p.add_argument("--junit", help="Write JUnit XML report to a file path")
    return p


def run_checks(urls: List[str], timeout_s: float, method: str, envs: List[str], files: List[str]) -> RunResult:
    results = []
    start = time.time()

    results.append(python_runtime_check())
    if envs:
        results.append(env_vars_check(envs))
    if files:
        results.append(files_exist_check(files))
    if urls:
        results.append(url_reachability_check(urls, timeout_s=timeout_s, method=method))

    ok = all(r.ok for r in results)
    meta = {"duration_s": round(time.time() - start, 3)}
    return RunResult(ok=ok, results=results, meta=meta)


def main(argv: List[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    run = run_checks(args.url, args.timeout, args.method, args.require_env, args.require_file)

    sys.stdout.write(to_pretty_text(run))

    if args.json_out:
        write_json(run, args.json_out)
    if args.print_json:
        import json
        sys.stdout.write(json.dumps(run.to_dict(), indent=2, sort_keys=True) + "\n")
    if args.junit:
        write_junit(run, args.junit)

    return 0 if run.ok else 2


if __name__ == "__main__":
    raise SystemExit(main())