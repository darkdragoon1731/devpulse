from devpulse.scanner import scan_project


def test_scan_empty_project_reports_missing_basics(tmp_path):
    result = scan_project(tmp_path)
    checks = {finding.check for finding in result.findings}
    assert "configuration" in checks
    assert result.files_scanned == 0
    assert 0 <= result.score <= 100


def test_scan_project_with_readme_and_license(tmp_path):
    (tmp_path / "README.md").write_text("# Demo\n", encoding="utf-8")
    (tmp_path / "LICENSE").write_text("MIT\n", encoding="utf-8")
    (tmp_path / ".gitignore").write_text(".venv/\n", encoding="utf-8")
    (tmp_path / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")
    result = scan_project(tmp_path)
    messages = [finding.message for finding in result.findings]
    assert "Project has no README file." not in messages
    assert "No license file found." not in messages


def test_scanner_skips_virtual_environment(tmp_path):
    (tmp_path / ".venv").mkdir()
    (tmp_path / ".venv" / "bad.py").write_text("not valid !!!", encoding="utf-8")
    result = scan_project(tmp_path)
    assert not any("syntax error" in finding.message for finding in result.findings)
