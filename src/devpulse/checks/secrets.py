"""Heuristic secret detection with redacted output."""

from __future__ import annotations

import re
from pathlib import Path

from devpulse.models import Finding


PATTERNS = [
    ("private-key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("credential-assignment", re.compile(
        r"(?i)\b(?:api[_-]?key|access[_-]?token|secret[_-]?key|password)\b"
        r"\s*[:=]\s*['\"]?([A-Za-z0-9_./+=-]{12,})"
    )),
    ("github-token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b")),
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
]


def check_secrets(root: Path, files: list[Path]) -> list[Finding]:
    findings: list[Finding] = []
    for path in files:
        if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".zip", ".gz", ".db", ".sqlite"}:
            continue
        try:
            if path.stat().st_size > 1_000_000:
                continue
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            continue
        for number, line in enumerate(content.splitlines(), 1):
            for label, pattern in PATTERNS:
                if pattern.search(line):
                    findings.append(Finding(
                        "secrets", "high", f"Possible {label} detected; value redacted.",
                        path.relative_to(root).as_posix(), number,
                        "If genuine, revoke and rotate the credential, then move it to an environment variable or secret store.",
                    ))
                    break
    return findings
