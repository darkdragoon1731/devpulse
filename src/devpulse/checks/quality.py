"""Lightweight source-code quality checks."""

import ast
from pathlib import Path

from devpulse.models import Finding


MAX_LINE_LENGTH = 120
MAX_SOURCE_BYTES = 500_000


def check_code_quality(root: Path, files: list[Path]) -> list[Finding]:
    findings: list[Finding] = []
    for path in files:
        if path.suffix != ".py":
            continue
        relative = path.relative_to(root).as_posix()
        try:
            if path.stat().st_size > MAX_SOURCE_BYTES:
                findings.append(Finding(
                    "code-quality", "low", "Python source file is unusually large.",
                    relative, recommendation="Consider splitting this module into smaller, focused modules.",
                ))
                continue
            source = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            continue

        try:
            ast.parse(source, filename=relative)
        except SyntaxError as error:
            findings.append(Finding(
                "code-quality", "high", f"Python syntax error: {error.msg}.",
                relative, error.lineno,
                "Fix the syntax error so the module can be imported and tested.",
            ))
        for number, line in enumerate(source.splitlines(), 1):
            if len(line) > MAX_LINE_LENGTH:
                findings.append(Finding(
                    "code-quality", "low",
                    f"Line is {len(line)} characters long (limit: {MAX_LINE_LENGTH}).",
                    relative, number, "Break the line into smaller expressions for readability.",
                ))
            stripped = line.strip()
            if "TODO" in stripped or "FIXME" in stripped:
                findings.append(Finding(
                    "code-quality", "low", "Unresolved TODO/FIXME marker.",
                    relative, number, "Resolve the marker or track it in an issue.",
                ))
    return findings
