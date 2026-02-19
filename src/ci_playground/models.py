from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class CheckResult:
    name: str
    ok: bool
    details: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None


@dataclass
class RunResult:
    ok: bool
    results: List[CheckResult]
    meta: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "ok": self.ok,
            "meta": self.meta,
            "results": [
                {
                    "name": r.name,
                    "ok": r.ok,
                    "details": r.details,
                    "error": r.error,
                }
                for r in self.results
            ],
        }
        