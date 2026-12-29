"""Repository and project configuration checks."""

from pathlib import Path

from devpulse.models import Finding


def check_configuration(root: Path, files: list[Path]) -> list[Finding]:
    findings: list[Finding] = []
    names = {p.name for p in files}
    relative = {p.relative_to(root).as_posix() for p in files}

    if "README.md" not in names and "README.rst" not in names:
        findings.append(Finding(
            "configuration", "low", "Project has no README file.", ".",
            recommendation="Add a README describing setup, usage, and contribution guidelines.",
        ))
    if "LICENSE" not in names and "LICENSE.md" not in names and "LICENSE.txt" not in names:
        findings.append(Finding(
            "configuration", "low", "No license file found.", ".",
            recommendation="Add a license so users know how the project may be used.",
        ))
    if ".gitignore" not in names:
        findings.append(Finding(
            "configuration", "low", "No .gitignore file found.", ".",
            recommendation="Ignore virtual environments, caches, build output, and local secrets.",
        ))
    if ".env" in names:
        findings.append(Finding(
            "configuration", "medium", "A file named .env is present in the project.",
            ".env", recommendation="Ensure local environment files are ignored and never commit real credentials.",
        ))
    if "pyproject.toml" not in names and "setup.py" not in names and "package.json" not in names:
        findings.append(Finding(
            "configuration", "low", "No common project manifest found.", ".",
            recommendation="Add a project manifest such as pyproject.toml or package.json.",
        ))
    for item in relative:
        if item.startswith(".github/workflows/") and item.endswith((".yml", ".yaml")):
            try:
                text = (root / item).read_text(encoding="utf-8")
            except (OSError, UnicodeError):
                continue
            if "pull_request_target" in text and "checkout@" in text:
                findings.append(Finding(
                    "configuration", "high",
                    "Workflow uses pull_request_target with checkout; review untrusted-code execution risk.",
                    item, recommendation="Avoid checking out or executing untrusted pull-request code in privileged workflows.",
                ))
    return findings
