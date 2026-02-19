from __future__ import annotations

import datetime as _dt
import json
import os

from .models import RunResult


def to_pretty_text(run: RunResult) -> str:
    lines = []
    status = "PASS" if run.ok else "FAIL"
    lines.append(f"ci-preflight: {status}")
    if run.meta:
        lines.append(f"meta: {run.meta}")
    for r in run.results:
        icon = "✅" if r.ok else "❌"
        lines.append(f"{icon} {r.name}")
        if r.details:
            lines.append(f"    details: {r.details}")
        if r.error:
            lines.append(f"    error: {r.error}")
    return "\n".join(lines) + "\n"


def write_json(run: RunResult, path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(run.to_dict(), f, indent=2, sort_keys=True)


def write_junit(run: RunResult, path: str, suite_name: str = "ci-preflight") -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    ts = _dt.datetime.utcnow().replace(microsecond=0).isoformat() + "Z"
    tests = len(run.results)
    failures = sum(1 for r in run.results if not r.ok)

    def esc(s: str) -> str:
        return (
            s.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
            .replace("'", "&apos;")
        )

    cases = []
    for r in run.results:
        if r.ok:
            cases.append(f'<testcase classname="{esc(suite_name)}" name="{esc(r.name)}" />')
        else:
            msg = esc(r.error or "failed")
            details = esc(str(r.details))
            cases.append(
                f'<testcase classname="{esc(suite_name)}" name="{esc(r.name)}">'
                f'<failure message="{msg}">{details}</failure>'
                f"</testcase>"
            )

    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<testsuite name="{esc(suite_name)}" tests="{tests}" failures="{failures}" timestamp="{ts}">\n'
        + "\n".join(cases)
        + "\n</testsuite>\n"
    )

    with open(path, "w", encoding="utf-8") as f:
        f.write(xml)