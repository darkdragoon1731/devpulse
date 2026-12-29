# Contributing to DevPulse

Thanks for considering a contribution. Small, focused improvements are welcome, including bug fixes, tests, documentation, examples, and feedback from real-world use.

## Before you start

- Search open and closed issues to see whether the problem is already tracked.
- For a substantial change, open an issue first so we can agree on the approach.
- Please do not claim an issue unless you are ready to work on it; maintainers may reassign inactive work.

## Development setup

1. Use Python 3.11 or newer.
2. Fork the repository and clone your fork.
3. Create a virtual environment: `python -m venv .venv`.
4. Activate it: `source .venv/bin/activate` (Windows: `.venv\\Scripts\\activate`).
5. Upgrade packaging tools: `python -m pip install --upgrade pip`.
6. Install development dependencies: `python -m pip install -e ".[dev]"`.
7. Run the test suite: `python -m pytest`.

## Pull request guidelines

- Keep changes focused, deterministic, and easy to review.
- Add or update tests for every behavior change.
- Preserve the standard-library-only runtime dependency goal unless a dependency is justified.
- Never add real credentials, tokens, private paths, or personal data to tests or examples.
- Explain user-visible behavior and limitations in the README or relevant docs.
- Avoid broad formatting or unrelated refactors in a feature PR.
- Be respectful and constructive in review discussions.

## Good first contributions

- Add tests for an existing edge case.
- Improve error messages or documentation examples.
- Add support for another common manifest format with fixtures.
- Improve cross-platform CI coverage.
- Report false positives or false negatives with a minimal, sanitized example.

## Security reports

Do not publish active credentials or exploit details in public issues. Follow [SECURITY.md](SECURITY.md) for private vulnerability reporting. Revoke exposed credentials immediately.

## Review process

A maintainer will review scope, tests, documentation, and compatibility. CI must pass before a change is merged. Review times depend on maintainer availability; please be patient and keep discussion focused.
