# Commands

## Package Management

```bash
# Install dependencies
uv sync

# Add a new dependency
uv add google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client

# Add a development dependency
uv add --dev pytest pytest-cov pytest-mock

# Remove a dependency
uv remove <package>

# Update dependencies
uv lock --upgrade
```

## Testing

```bash
# Run all tests
uv run pytest

# Run tests with coverage
uv run pytest --cov=src/gmail_flow

# Run tests with coverage report
uv run pytest --cov=src/gmail_flow --cov-report=html

# Run specific test file
uv run pytest tests/domain/test_email.py

# Run specific test
uv run pytest tests/domain/test_email.py::test_email_address_parsing

# Run tests in parallel
uv run pytest -n auto

# Run tests with verbose output
uv run pytest -v
```

## Code Quality

```bash
# Run all quality checks (recommended)
pre-commit run --all-files

# Install pre-commit hooks (one-time setup)
pre-commit install

# Linting with ruff
uv run ruff check .                 # Check for issues
uv run ruff check --fix .           # Auto-fix issues
uv run ruff check src/              # Check specific directory

# Formatting with ruff
uv run ruff format .                # Format all files
uv run ruff format --check .        # Check formatting without changes
uv run ruff format src/             # Format specific directory
```

## Running Examples/Demos

```bash
# Run example script (if available)
uv run python examples/read_emails.py

# Run with specific Python version
uv run --python 3.11 python examples/read_emails.py
```

## Project Info

```bash
# Show project dependencies
uv tree

# Show outdated dependencies
uv lock --upgrade --dry-run

# Show Python version
uv run python --version
```

## Building & Publishing

```bash
# Build the package
uv build

# Publish to PyPI (requires credentials)
uv publish
```

## Virtual Environment

```bash
# Activate virtual environment (if needed)
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows

# Deactivate
deactivate
