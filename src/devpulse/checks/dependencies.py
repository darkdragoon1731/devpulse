"""Dependency manifest checks for Python projects."""

from __future__ import annotations

import re
from pathlib import Path

from devpulse.models import Finding


REQUIREMENT_FILES = {"requirements.txt", "requirements-dev.txt", "requirements-prod.txt"}
PINNED = re.compile(r"^[A-Za-z0-9_.-]+\s*(===|==|~=|!=|<=|>=|<|>)\s*[^\s;]+")
NAME = re.compile(r"^([A-Za-z0-9_.-]+)")


def check_dependencies(root: Path, files: list[Path]) -> list[Finding]:
    findings: list[Finding] = []
    seen: dict[str, str] = {}
    manifests = [p for p in files if p.name in REQUIREMENT_FILES]
    for path in manifests:
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeError):
            continue
        for number, raw in enumerate(lines, 1):
            line = raw.strip()
            if not line or line.startswith(("#", "-", "git+", "http:", "https:")):
                continue
            match = NAME.match(line)
            if not match:
                findings.append(Finding(
                    "dependencies", "low", "Could not parse requirement entry.",
                    path.relative_to(root).as_posix(), number,
                    "Use a standard PEP 508 requirement entry.",
                ))
                continue
            package = match.group(1).lower().replace("_", "-")
            if package in seen:
                findings.append(Finding(
                    "dependencies", "medium", f"Duplicate dependency declaration: {package}.",
                    path.relative_to(root).as_posix(), number,
                    f"Compare this entry with {seen[package]} and keep one declaration.",
                ))
            else:
                seen[package] = f"{path.relative_to(root).as_posix()}:{number}"
            if not PINNED.match(line):
                findings.append(Finding(
                    "dependencies", "low", f"Dependency '{package}' is not version-pinned.",
                    path.relative_to(root).as_posix(), number,
                    "Consider a tested version constraint or a lock file for reproducible builds.",
                ))
    return findings
