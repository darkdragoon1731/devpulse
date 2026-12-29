"""Built-in DevPulse checks."""

from pathlib import Path

from devpulse.models import Finding
from devpulse.checks.community import check_community
from devpulse.checks.config import check_configuration
from devpulse.checks.dependencies import check_dependencies
from devpulse.checks.quality import check_code_quality
from devpulse.checks.secrets import check_secrets


def run_checks(root: Path, files: list[Path]) -> list[Finding]:
    findings: list[Finding] = []
    findings.extend(check_dependencies(root, files))
    findings.extend(check_secrets(root, files))
    findings.extend(check_configuration(root, files))
    findings.extend(check_code_quality(root, files))
    findings.extend(check_community(root, files))
    return findings
