from devpulse.checks.community import check_community


def test_missing_community_guidance_is_reported(tmp_path):
    findings = check_community(tmp_path, [])
    messages = {finding.message for finding in findings}
    assert "Missing community document: CONTRIBUTING.md." in messages
    assert "Missing community document: SECURITY.md." in messages
    assert "No issue form or issue template found." in messages
    assert "No GitHub Actions workflow found." in messages


def test_complete_community_setup_has_no_findings(tmp_path):
    paths = [
        "CONTRIBUTING.md",
        "CODE_OF_CONDUCT.md",
        "SECURITY.md",
        "SUPPORT.md",
        ".github/ISSUE_TEMPLATE/config.yml",
        ".github/ISSUE_TEMPLATE/bug_report.yml",
        ".github/PULL_REQUEST_TEMPLATE.md",
        ".github/workflows/ci.yml",
        ".github/dependabot.yml",
        "pyproject.toml",
    ]
    files = []
    for name in paths:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# fixture\n", encoding="utf-8")
        files.append(path)

    assert check_community(tmp_path, files) == []
