# DevPulse

**A local-first open-source project health and maintainer-readiness toolkit.**

DevPulse helps maintainers spot avoidable project risks and contributor-experience gaps before they become problems. It scans a repository and produces readable terminal output or machine-readable JSON.

> **Status: early alpha.** Checks are intentionally lightweight and heuristic. DevPulse does not replace security audits, dependency vulnerability databases, human review, or community moderation.

## What it checks

| Area | Examples |
| --- | --- |
| Dependencies | Unpinned and duplicate entries in Python requirements files and static `pyproject.toml` dependency lists |
| Secret hygiene | Likely credentials in text files, with matched values redacted |
| Repository configuration | Missing README, license, ignore file, or project manifest; risky workflow patterns |
| Python quality | Syntax errors, long lines, large source files, and TODO/FIXME markers |
| Community readiness | Missing contribution, security, support, or conduct guidance; missing issue/PR templates; missing CI and Dependabot configuration |

DevPulse never uploads your source code. Scanning is local and has no runtime third-party dependencies.

## Quick start

Requirements: Python 3.11 or newer.

```bash
git clone https://github.com/darkdragoon1731/devpulse.git
cd devpulse
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
devpulse .
```

## Usage

Scan the current directory:

```bash
devpulse .
```

Print JSON:

```bash
devpulse . --format json
```

Save a report:

```bash
devpulse . --format json --output devpulse-report.json
```

Fail a CI job when high-severity findings exist:

```bash
devpulse . --fail-on high
```

See all options with `devpulse --help`. You can also run it without installing the console command:

```bash
python -m devpulse . --format text
```

## GitHub Actions

DevPulse itself is tested on Python 3.11, 3.12, and 3.13. To scan another repository, add a workflow such as:

```yaml
name: Repository health
on:
  pull_request:
  workflow_dispatch:
permissions:
  contents: read
jobs:
  scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: python -m pip install https://github.com/darkdragoon1731/devpulse/archive/refs/heads/main.zip
      - run: devpulse . --format json --output devpulse-report.json
      - uses: actions/upload-artifact@v4
        with:
          name: devpulse-report
          path: devpulse-report.json
```

Review workflow permissions and pin third-party Actions to full commit SHAs according to your organization's security policy before using this in production.

## Python dependencies

DevPulse checks `requirements.txt`, `requirements-dev.txt` and `requirements-prod.txt` together. It also reads static PEP 621 entries in `[project].dependencies` and each `[project.optional-dependencies]` list in `pyproject.toml`. Each TOML list is checked separately, so the same package can appear in different extras. TOML findings use a group and a one-based item number because the parser does not provide source lines.

These are text checks for repeated names and missing version constraints. They do not evaluate environment markers, resolve URLs, load dynamic dependencies or run a build backend. Unreadable or malformed TOML, non-list groups and non-string entries are skipped.

## How scanning works

- Common generated directories, virtual environments, caches, and dependency folders are skipped.
- Symbolic links are not followed.
- The scanner has a file-count limit and per-file size limits for text checks.
- Secret findings include the file and line, never the matched credential value.
- Community checks look for repository guidance and workflow files; they do not judge the quality of those documents or whether a community is healthy.

A finding is a prompt for human review, not proof of exploitability or project failure. A clean report is not a security guarantee. False positives and false negatives are possible.

## Contributing

We welcome focused bug fixes, tests, documentation improvements, and thoughtful feature proposals.

1. Read [CONTRIBUTING.md](CONTRIBUTING.md).
2. Search existing issues before opening a new one.
3. Start with issues labelled `good first issue` or `help wanted`.
4. Add tests for behavior changes and explain limitations.
5. Submit a pull request using the repository template.

Please follow our [Code of Conduct](CODE_OF_CONDUCT.md). For vulnerabilities, use the private process in [SECURITY.md](SECURITY.md), not a public issue. For help, see [SUPPORT.md](SUPPORT.md).

## Roadmap

- [x] Local repository scan and JSON reporting
- [x] Contributor documentation and governance checks
- [x] GitHub issue forms, PR template, and dependency update configuration
- [ ] Add support for JavaScript and Rust project manifests
- [ ] Add configurable check profiles and ignore rules
- [ ] Publish versioned releases and package artifacts
- [ ] Gather feedback from maintainers and contributors before stabilizing the scoring model

Roadmap items are proposals, not promises. Community feedback and maintainer capacity will guide priorities.

## License

DevPulse is distributed under the [MIT License](LICENSE).
