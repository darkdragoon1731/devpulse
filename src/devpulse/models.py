"""Shared data models for scan results."""

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


SEVERITIES = ("low", "medium", "high", "critical")


@dataclass(frozen=True)
class Finding:
    check: str
    severity: str
    message: str
    path: str
    line: int | None = None
    recommendation: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ScanResult:
    root: Path
    findings: list[Finding]
    files_scanned: int
    duration_seconds: float

    @property
    def score(self) -> int:
        penalties = {"low": 2, "medium": 5, "high": 12, "critical": 20}
        return max(0, 100 - sum(penalties.get(item.severity, 0) for item in self.findings))

    def to_dict(self) -> dict[str, Any]:
        return {
            "tool": "devpulse",
            "version": "0.1.0",
            "root": str(self.root),
            "score": self.score,
            "files_scanned": self.files_scanned,
            "duration_seconds": round(self.duration_seconds, 4),
            "summary": {
                severity: sum(1 for item in self.findings if item.severity == severity)
                for severity in SEVERITIES
            },
            "findings": [item.to_dict() for item in self.findings],
        }
