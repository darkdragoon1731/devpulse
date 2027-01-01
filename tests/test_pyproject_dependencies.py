import pytest

from devpulse.checks.dependencies import check_dependencies


@pytest.fixture
def manifest(tmp_path):
    def scan(text):
        path = tmp_path / "pyproject.toml"
        path.write_text(text, encoding="utf-8")
        return check_dependencies(tmp_path, [path])

    return scan


def test_constrained_dependencies_in_independent_extras(manifest):
    assert manifest("""
[project]
dependencies = ["demo[cli]>=2", "core~=1.0"]

[project.optional-dependencies]
pdf = ["renderer>=1.2"]
html = ["renderer==2"]
""") == []


def test_duplicate_and_unconstrained_entries_name_their_group(manifest):
    findings = manifest("""
[project]
dependencies = ["demo_pkg==1", "Demo-Pkg>=2", "unbounded"]

[project.optional-dependencies]
test = ["tool", "tool>=2"]
""")
    assert [(f.severity, f.message) for f in findings] == [
        ("medium", "Duplicate dependency declaration: demo-pkg."),
        ("low", "Dependency 'unbounded' is not version-pinned."),
        ("low", "Dependency 'tool' is not version-pinned."),
        ("medium", "Duplicate dependency declaration: tool."),
    ]
    assert all(f.path == "pyproject.toml" and f.line is None for f in findings)
    assert "project.dependencies item 2" in findings[0].recommendation
    assert "project.dependencies item 1" in findings[0].recommendation
    assert "project.optional-dependencies.test item 2" in findings[-1].recommendation


@pytest.mark.parametrize("text", [
    "",
    "[project",
    "[project]\ndynamic = ['dependencies']",
    "project = 'bad'",
    "[project]\ndependencies = 'not an array'",
    "[project]\noptional-dependencies = ['bad']",
    "[project.optional-dependencies]\ntest = [123, false]",
    "[build-system]\nrequires = ['backend']\nbuild-backend = 'never_import_this'",
])
def test_missing_or_malformed_project_data_is_ignored(manifest, text):
    assert manifest(text) == []


def test_requirements_keep_line_numbers_and_are_independent_of_project(tmp_path):
    req = tmp_path / "requirements.txt"
    req.write_text("# comment\ndemo==1\ndemo\n", encoding="utf-8")
    project = tmp_path / "pyproject.toml"
    project.write_text('[project]\ndependencies = ["demo==1"]', encoding="utf-8")
    findings = check_dependencies(tmp_path, [req, project])
    assert [f.line for f in findings] == [3, 3]
    assert "requirements.txt:2" in findings[0].recommendation
