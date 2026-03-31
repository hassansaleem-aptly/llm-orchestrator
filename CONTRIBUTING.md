# Contributing to LLM Orchestrator

Thank you for your interest in contributing! This document covers how to get started, the development workflow, and our standards.

---

## Table of Contents
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Code Style](#code-style)
- [Running Tests](#running-tests)
- [Submitting a Pull Request](#submitting-a-pull-request)
- [Reporting Issues](#reporting-issues)

---

## Getting Started

1. **Fork** the repository on GitHub.
2. **Clone** your fork locally:
   ```bash
   git clone https://github.com/hassansaleem-aptly/llm-orchestrator.git
   cd llm-orchestrator
   ```
3. Add the upstream remote:
   ```bash
   git remote add upstream https://github.com/hassansaleem-aptly/llm-orchestrator.git
   ```

---

## Development Setup

```bash
# Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Linux / macOS
.venv\Scripts\activate           # Windows

# Install dependencies including dev tools
pip install -r requirements.txt
pip install ruff mypy pytest pytest-asyncio httpx

# Copy and configure environment
cp .env.example .env
```

---

## Code Style

We use **Ruff** for linting and formatting.

```bash
# Check for lint errors
ruff check .

# Auto-fix safe issues
ruff check . --fix

# Format code
ruff format .
```

Key conventions:
- Follow **PEP 8** naming (`snake_case` for functions/variables, `PascalCase` for classes).
- All public functions and classes must have **docstrings**.
- Keep modules focused — one responsibility per file.
- Use **type hints** everywhere.

---

## Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run a specific file
pytest tests/unit/test_model_service.py -v

# With coverage
pytest tests/ --cov=app --cov-report=term-missing
```

When adding a feature, include both **unit tests** (`tests/unit/`) and, where relevant, **integration tests** (`tests/integration/`).

---

## Submitting a Pull Request

1. Create a feature branch from `develop`:
   ```bash
   git checkout -b feature/my-new-feature
   ```
2. Make your changes and commit with a clear message:
   ```bash
   git commit -m "feat: add streaming logprobs support"
   ```
3. Push to your fork and open a PR against `develop` (not `main`).
4. Fill in the PR template completely.
5. Ensure the CI checks pass before requesting a review.

**Commit message format** (loosely follows Conventional Commits):
- `feat:` — new feature
- `fix:` — bug fix
- `docs:` — documentation only
- `refactor:` — internal change, no feature/fix
- `test:` — test additions or fixes
- `chore:` — build, CI, or tooling

---

## Reporting Issues

Use the GitHub issue templates:
- **Bug Report** — for unexpected behaviour or crashes.
- **Feature Request** — for new ideas or improvements.

Please search existing issues before opening a new one.
