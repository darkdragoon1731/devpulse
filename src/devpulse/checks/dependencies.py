"""Dependency manifest checks for Python projects."""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

from devpulse.models import Finding


REQUIREMENT_FILES = {"requirements.txt", "requirements-dev.txt", "requirements-prod.txt"}
PINNED = re.compile(r"^[A-Za-z0-9_.-]+(?:\s*\[[^\]]+\])?\s*(===|==|~=|!=|<=|>=|<|>)\s*[^\s;]+")
NAME = re.compile(r"^([A-Za-z0-9_.-]+)")


def _check_entries(path: str, entries: list[object], seen: dict[str, str], group: str = "") -> list[Finding]:
    findings: list[Finding] = []
    for number, raw in enumerate(entries, 1):
        if not isinstance(raw, str):
            continue
        line = raw.strip()
        if not line or line.startswith(("#", "-", "git+", "http:", "https:")):
            continue
        line_number = None if group else number
        location = f"{group} item {number}" if group else f"{path}:{number}"
        hint = f"Check {location}. " if group else ""
        match = NAME.match(line)
        if not match:
            findings.append(Finding(
                "dependencies", "low", "Could not parse requirement entry.",
                path, line_number,
                hint + "Use a standard PEP 508 requirement entry.",
            ))
            continue
        package = match.group(1).lower().replace("_", "-")
        if package in seen:
            findings.append(Finding(
                "dependencies", "medium", f"Duplicate dependency declaration: {package}.",
                path, line_number,
                hint + f"Compare this entry with {seen[package]} and keep one declaration.",
            ))
        else:
            seen[package] = location
        if not PINNED.match(line):
            findings.append(Finding(
                "dependencies", "low", f"Dependency '{package}' is not version-pinned.",
                path, line_number,
                hint + "Consider a tested version constraint or a lock file for reproducible builds.",
            ))
    return findings


def _check_pyproject(path: Path, relative: str) -> list[Finding]:
    try:
        with path.open("rb") as stream:
            project = tomllib.load(stream).get("project")
    except (OSError, UnicodeError, tomllib.TOMLDecodeError, RecursionError):
        return []
    if not isinstance(project, dict):
        return []

    findings: list[Finding] = []
    dependencies = project.get("dependencies")
    if isinstance(dependencies, list):
        findings.extend(_check_entries(relative, dependencies, {}, "project.dependencies"))

    # Each extra can be installed independently and can repeat packages from other groups.
    extras = project.get("optional-dependencies")
    if isinstance(extras, dict):
        for name, entries in extras.items():
            if isinstance(entries, list):
                findings.extend(_check_entries(relative, entries, {}, f"project.optional-dependencies.{name}"))
    return findings


def check_dependencies(root: Path, files: list[Path]) -> list[Finding]:
    findings: list[Finding] = []
    seen: dict[str, str] = {}
    for path in files:
        if path.name == "pyproject.toml":
            findings.extend(_check_pyproject(path, path.relative_to(root).as_posix()))
        elif path.name in REQUIREMENT_FILES:
            try:
                lines = path.read_text(encoding="utf-8").splitlines()
            except (OSError, UnicodeError):
                continue
            findings.extend(_check_entries(path.relative_to(root).as_posix(), lines, seen))
    return findings
