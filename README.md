# DevPulse

**A lightweight developer project health scanner.**

DevPulse scans a local project for common dependency, security, configuration, and code-quality problems. It produces readable terminal output and machine-readable JSON reports, and can run in GitHub Actions.

> Early MVP: static checks only. DevPulse does not install packages, execute project code, or replace a dedicated security scanner.

## Features

- **Dependency hygiene:** inspect Python requirement files for unpinned dependencies, duplicate entries, and malformed requirement lines.
- **Secret detection:** identify likely API keys, tokens, and passwords in text files while redacting matched values.
- **Configuration checks:** flag missing project metadata and common unsafe repository configuration.
- **Code quality:** find TODO/FIXME markers, unusually long Python lines, large source files, and Python syntax errors.
- **Reports:** human-readable terminal summary or JSON output, with optional output file.
- **CI-ready:** run the same checks locally or in GitHub Actions.

## Requirements

- Python 3.11 or newer
- No runtime third-party dependencies

## Install from source

```bash
git clone https://github.com/darkdragoon1731/devpulse.git
cd devpulse
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
python -m pip install -e ".[dev]"
```

## Usage

Scan the current directory:

```bash
devpulse .
```

Emit JSON to the terminal:

```bash
devpulse . --format json
```

Save a JSON report:

```bash
devpulse . --format json --output devpulse-report.json
```

Fail CI when high-severity findings exist:

```bash
devpulse . --fail-on high
```

Show all options:

```bash
devpulse --help
```

You can also run without installing the console command:

```bash
python -m devpulse . --format text
```

## What gets scanned?

DevPulse skips common generated and dependency directories such as `.git`, virtual environments, `node_modules`, build output, and cache folders. It does not follow symbolic links. Secret scanning is limited to readable text-like files and reports the file and line, never the matched secret itself.

Checks are heuristic. Review findings before making changes; a finding is not proof of exploitability, and a clean report is not a security guarantee.

## Exit codes

- `0`: scan completed and the selected failure threshold was not reached
- `1`: scan completed and at least one finding met `--fail-on`
- `2`: invalid arguments or scan could not be completed

## Development

```bash
python -m pip install -e ".[dev]"
pytest
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidance. DevPulse is released under the MIT License.
