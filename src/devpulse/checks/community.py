"""Checks for contributor-facing repository health and governance."""

from pathlib import Path

from devpulse.models import Finding


def check_community(root: Path, files: list[Path]) -> list[Finding]:
    """Report missing contributor documentation and collaboration workflows."""
    relative = {path.relative_to(root).as_posix() for path in files}
    findings: list[Finding] = []

    required_docs = {
        "CONTRIBUTING.md": "Explain how newcomers can set up the project, run tests, and submit changes.",
        "CODE_OF_CONDUCT.md": "Publish clear expectations for respectful, inclusive participation.",
        "SECURITY.md": "Explain how to privately report vulnerabilities and how they are handled.",
        "SUPPORT.md": "Tell users where to ask questions and how to report bugs.",
    }
    for filename, recommendation in required_docs.items():
        if filename not in relative:
            findings.append(Finding(
                "community", "low", f"Missing community document: {filename}.",
                filename, recommendation=recommendation,
            ))

    github_files = {
        ".github/ISSUE_TEMPLATE/config.yml",
        ".github/PULL_REQUEST_TEMPLATE.md",
    }
    for filename in sorted(github_files):
        if filename not in relative:
            findings.append(Finding(
                "community", "low", f"Missing contributor workflow file: {filename}.",
                filename,
                recommendation="Add a clear GitHub template so reports and pull requests include useful context.",
            ))

    has_issue_template = any(
        path.startswith(".github/ISSUE_TEMPLATE/")
        and path.endswith((".yml", ".yaml", ".md"))
        and path != ".github/ISSUE_TEMPLATE/config.yml"
        for path in relative
    )
    if not has_issue_template:
        findings.append(Finding(
            "community", "low", "No issue form or issue template found.",
            ".github/ISSUE_TEMPLATE/",
            recommendation="Add bug-report and feature-request templates with reproducible details.",
        ))

    has_ci = any(
        path.startswith(".github/workflows/") and path.endswith((".yml", ".yaml"))
        for path in relative
    )
    if not has_ci:
        findings.append(Finding(
            "community", "medium", "No GitHub Actions workflow found.",
            ".github/workflows/",
            recommendation="Add CI that runs tests on pull requests before changes are merged.",
        ))

    if "pyproject.toml" in relative and ".github/dependabot.yml" not in relative:
        findings.append(Finding(
            "community", "low", "No Dependabot configuration found.",
            ".github/dependabot.yml",
            recommendation="Enable automated dependency update pull requests for GitHub Actions and supported package ecosystems.",
        ))

    return findings
