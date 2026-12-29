"""Project traversal and check orchestration."""

from __future__ import annotations

import time
from pathlib import Path

from devpulse.checks import run_checks
from devpulse.models import ScanResult


SKIP_DIRS = {
    ".git", ".hg", ".svn", ".venv", "venv", "env", "__pycache__",
    ".mypy_cache", ".pytest_cache", ".ruff_cache", "node_modules",
    "dist", "build", "site-packages", ".tox", ".idea", ".vscode",
}
MAX_FILES = 20_000


def iter_project_files(root: Path):
    count = 0
    for current, dirs, names in __import__("os").walk(root, followlinks=False):
        dirs[:] = sorted(
            name for name in dirs
            if name not in SKIP_DIRS and not (Path(current) / name).is_symlink()
        )
        for name in sorted(names):
            path = Path(current) / name
            if path.is_symlink() or not path.is_file():
                continue
            count += 1
            if count > MAX_FILES:
                return
            yield path


def scan_project(project: str | Path) -> ScanResult:
    root = Path(project).expanduser().resolve()
    if not root.exists():
        raise FileNotFoundError(f"Project path does not exist: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"Project path is not a directory: {root}")

    started = time.perf_counter()
    files = list(iter_project_files(root))
    findings = run_checks(root, files)
    return ScanResult(
        root=root,
        findings=sorted(
            findings,
            key=lambda item: (
                ("critical", "high", "medium", "low").index(item.severity),
                item.path,
                item.line or 0,
                item.check,
            ),
        ),
        files_scanned=len(files),
        duration_seconds=time.perf_counter() - started,
    )
