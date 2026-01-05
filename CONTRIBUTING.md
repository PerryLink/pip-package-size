# Contributing to pip-package-size

Thank you for your interest in contributing to `pip-package-size`.

This project is currently **personally led and actively maintained by PerryLink**. Community feedback, bug reports, documentation fixes, and focused pull requests are very welcome. For now, roadmap direction and release decisions remain centrally maintained to keep the project coherent and fast-moving.

## Project Maintenance Status

- Maintenance model: **single-maintainer led**
- Contributions welcome: **yes**
- Best first contributions: bug fixes, tests, docs improvements, CLI UX polish
- Large feature proposals: please open an Issue first before starting implementation

## How to Report a Bug

Please open a GitHub Issue and include the following:

- Python version
- OS and shell environment
- Installation method (`pip`, local source, virtualenv, conda, etc.)
- Exact command you ran
- Expected behavior
- Actual behavior
- Error message or terminal output
- Minimal reproduction steps

A good issue title example:

```text
bug: --min-size fails when value contains lowercase unit on Windows
```

## Local Development Setup

```bash
git clone https://github.com/PerryLink/pip-package-size.git
cd pip-package-size
python -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install click rich pytest pytest-cov black ruff
```

Run tests:

```bash
python -m pytest tests -q
```

Run the CLI locally:

```bash
PYTHONPATH=src python -m pip_package_size --plain
```

## Code Style

Please keep contributions aligned with the current codebase style:

- Follow **PEP 8**
- Keep functions focused and small
- Prefer clear CLI behavior over clever abstractions
- Add or update tests for behavior changes
- Make sure the full test suite passes before opening a PR

Recommended checks:

```bash
python -m pytest tests -q
python -m black --check src tests
python -m ruff check src tests
```

## Pull Request Process

1. Fork the repository and create a focused branch
2. Make one logical change at a time
3. Add or update tests
4. Update documentation if behavior changes
5. Ensure the branch is clean and passes checks
6. Open a Pull Request with:
   - what changed
   - why it changed
   - how it was tested

PR title examples:

```text
fix: handle invalid site-packages path gracefully
feat: add markdown export output
docs: improve README quick start section
```

## Feature Requests

Feature requests are welcome, but please prefer:

- one problem per issue
- a clear use case
- why the feature belongs in the core tool
- examples of expected CLI behavior

## Community Expectations

Be respectful, concise, and practical. High-signal issues and PRs are much easier to review and merge.

## Call to Action

If you find this project helpful, please give it a ⭐️ Star!
