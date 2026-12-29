from devpulse.checks.dependencies import check_dependencies
from devpulse.checks.secrets import check_secrets
from devpulse.checks.quality import check_code_quality


def test_unpinned_dependency_is_reported(tmp_path):
    req = tmp_path / "requirements.txt"
    req.write_text("requests\nflask==3.0.0\n", encoding="utf-8")
    findings = check_dependencies(tmp_path, [req])
    assert any("not version-pinned" in finding.message for finding in findings)
    assert not any("flask" in finding.message for finding in findings)


def test_secret_value_is_never_in_finding(tmp_path):
    source = tmp_path / "settings.py"
    source.write_text('API_KEY = "abcdefghijklmnop123456"\n', encoding="utf-8")
    findings = check_secrets(tmp_path, [source])
    assert findings
    assert "abcdefghijklmnop123456" not in repr(findings)
    assert "redacted" in findings[0].message


def test_python_syntax_error_is_reported(tmp_path):
    source = tmp_path / "broken.py"
    source.write_text("def broken(:\n    pass\n", encoding="utf-8")
    findings = check_code_quality(tmp_path, [source])
    assert any("syntax error" in finding.message for finding in findings)
