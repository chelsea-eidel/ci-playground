from __future__ import annotations

import os
import platform
import socket
import ssl
import time
import urllib.parse
import urllib.request
from typing import Dict, Iterable, List, Optional, Tuple

from .models import CheckResult


def python_runtime_check() -> CheckResult:
    return CheckResult(
        name="python_runtime",
        ok=True,
        details={
            "python_version": platform.python_version(),
            "implementation": platform.python_implementation(),
            "platform": platform.platform(),
        },
    )


def env_vars_check(required: Iterable[str]) -> CheckResult:
    missing: List[str] = [k for k in required if not os.getenv(k)]
    ok = len(missing) == 0
    return CheckResult(
        name="env_vars",
        ok=ok,
        details={"required": list(required), "missing": missing},
        error=None if ok else f"Missing required env vars: {', '.join(missing)}",
    )


def files_exist_check(paths: Iterable[str]) -> CheckResult:
    missing: List[str] = [p for p in paths if not os.path.exists(p)]
    ok = len(missing) == 0
    return CheckResult(
        name="files_exist",
        ok=ok,
        details={"paths": list(paths), "missing": missing},
        error=None if ok else f"Missing required files: {', '.join(missing)}",
    )


def _tcp_connect(host: str, port: int, timeout_s: float) -> Tuple[bool, Optional[float], Optional[str]]:
    start = time.perf_counter()
    try:
        with socket.create_connection((host, port), timeout=timeout_s):
            dur_ms = (time.perf_counter() - start) * 1000.0
            return True, dur_ms, None
    except Exception as e:
        return False, None, str(e)


def url_reachability_check(
    urls: Iterable[str],
    timeout_s: float = 5.0,
    method: str = "HEAD",
    user_agent: str = "ci-playground/0.1.0",
) -> CheckResult:
    results: Dict[str, Dict[str, object]] = {}
    all_ok = True

    for raw in urls:
        u = raw.strip()
        if not u:
            continue
        parsed = urllib.parse.urlparse(u)
        scheme = parsed.scheme.lower()
        host = parsed.hostname
        port = parsed.port
        if host is None or scheme not in {"http", "https"}:
            all_ok = False
            msg = f"Invalid URL (must be http/https): {u}"
            results[u] = {"ok": False, "error": msg}
            continue

        if port is None:
            port = 443 if scheme == "https" else 80

        tcp_ok, tcp_ms, tcp_err = _tcp_connect(host, port, timeout_s)
        entry: Dict[str, object] = {"tcp_ok": tcp_ok, "tcp_ms": tcp_ms, "port": port}

        http_ok = False
        http_status = None
        http_ms = None
        http_err = None

        if tcp_ok:
            req = urllib.request.Request(
                u,
                method=method.upper(),
                headers={"User-Agent": user_agent},
            )
            start = time.perf_counter()
            try:
                with urllib.request.urlopen(req, timeout=timeout_s, context=ssl.create_default_context()):
                    http_ms = (time.perf_counter() - start) * 1000.0
                    http_ok = True
                    http_status = 200
            except urllib.error.HTTPError as e:
                http_ms = (time.perf_counter() - start) * 1000.0
                http_status = int(getattr(e, "code", 0) or 0)
                http_ok = 200 <= http_status < 400
                http_err = str(e)
            except Exception as e:
                http_ms = (time.perf_counter() - start) * 1000.0
                http_err = str(e)
                http_ok = False
        else:
            http_err = tcp_err

        entry.update(
            {
                "http_ok": http_ok,
                "http_status": http_status,
                "http_ms": http_ms,
                "error": http_err or tcp_err,
            }
        )
        ok = bool(tcp_ok and http_ok)
        entry["ok"] = ok
        results[u] = entry

        if not ok:
            all_ok = False

    return CheckResult(
        name="url_reachability",
        ok=all_ok,
        details={"urls": results, "timeout_s": timeout_s, "method": method.upper()},
        error=None if all_ok else "One or more URLs were not reachable",
    )