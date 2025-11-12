# Python Library Patterns & Conventions

This document defines naming conventions, coding style, and API design patterns for Python libraries using hexagonal architecture.

## Naming Conventions

### Use Cases
- Pattern: `*UseCase` (snake_case for files)
- Method: `execute()` for main entry point
- Example: `ReadEmailsUseCase` in `read_emails_use_case.py`

### Domain Services
- Pattern: `*Service`
- Example: `EmailFilterService` in `email_filter_service.py`

### Value Objects
- Use clear, descriptive names (PascalCase for classes)
- Examples: `EmailAddress`, `EmailFilter`, `RecipientFilter`

### Entities
- Use nouns representing domain concepts
- Example: `Email`

### Errors
- Pattern: Custom exception classes inheriting from base errors
- Use descriptive names ending in `Error`
- Examples: `DomainError`, `InvalidEmailAddressError`, `EmailNotFoundError`

## Coding Style

### Type Preferences
- **Protocols**: Use for ports and abstractions (typing.Protocol)
- **Dataclasses**: Prefer for value objects and entities (frozen for value objects)
- **Enums**: Use for fixed sets of values (enum.Enum)
- **Classes**: Use for services and stateful components

### Type Hints
- Always use type hints for function parameters and return values
- Use `from __future__ import annotations` for forward references
- Use `list[T]`, `dict[K, V]` syntax (Python 3.11+)
- Use `Optional[T]` or `T | None` for optional values

### Construction Patterns
- Entities validate invariants in `__init__` or `__post_init__`
- Use class methods for alternative constructors (`@classmethod`)
- Keep constructors focused and clear

### Purity & Determinism
- Keep code deterministic and pure where possible
- Avoid side effects in Domain and Application layers
- Use async/await for I/O operations in Infrastructure
- Keep domain logic synchronous

## Public API Design

### Documentation
- Use docstrings for all public modules, classes, and functions
- Follow Google or NumPy docstring style
- Include parameter descriptions, return values, and raised exceptions
- Provide usage examples in module docstrings

### Example Docstring
```python
def parse_email_address(address: str) -> EmailAddress:
    """Parse an email address string into components.
    
    Args:
        address: Email address string in format 'local@domain'
        
    Returns:
        EmailAddress value object with local and domain parts
        
    Raises:
        InvalidEmailAddressError: If address format is invalid
        
    Example:
        >>> addr = parse_email_address("user@example.com")
        >>> addr.local
        'user'
    """
```

### Visibility
- Use `_` prefix for internal implementation details
- Only expose what's necessary in `__init__.py`
- Keep APIs simple and composable

### Versioning
- Follow semantic versioning for releases
- Document breaking changes in CHANGELOG
- Provide migration guides for major versions

## File Structure

### Source Layout
```
src/gmail_flow/
├── __init__.py
├── domain/
│   ├── __init__.py
│   ├── entities/
│   │   ├── __init__.py
│   │   └── email.py
│   ├── value_objects/
│   │   ├── __init__.py
│   │   ├── email_address.py
│   │   └── email_filter.py
│   ├── services/
│   │   ├── __init__.py
│   │   └── email_filter_service.py
│   └── errors.py
├── application/
│   ├── __init__.py
│   ├── ports/
│   │   ├── __init__.py
│   │   ├── gmail_client.py
│   │   └── oauth_token_provider.py
│   └── use_cases/
│       ├── __init__.py
│       ├── read_emails_use_case.py
│       ├── mark_as_read_use_case.py
│       └── filter_by_recipient_use_case.py
└── infrastructure/
    ├── __init__.py
    ├── gmail_api_client.py
    └── oauth2_token_manager.py
```

### Test Layout
```
tests/
├── __init__.py
├── domain/
│   ├── __init__.py
│   ├── test_email.py
│   ├── test_email_address.py
│   └── test_email_filter_service.py
├── application/
│   ├── __init__.py
│   └── test_read_emails_use_case.py
└── infrastructure/
    ├── __init__.py
    ├── test_gmail_api_client.py
    └── test_oauth2_token_manager.py
```

## Code Quality Automation

### Pre-commit Hooks
- Use pre-commit hooks for automated checks
- Run: `pre-commit run --all-files`
- Install once: `pre-commit install`
- Configure: `.pre-commit-config.yaml`, `pyproject.toml`

### Required Checks
- Ruff: Linting and formatting
- All checks must pass before committing

### Example .pre-commit-config.yaml
```yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.1.0
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format
```

## Dependency Import Rules

### Domain Layer
```python
# ✅ Allowed
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

# ❌ Forbidden
from gmail_flow.application import SomeUseCase
from gmail_flow.infrastructure import GmailClient
from google.oauth2 import credentials
```

### Application Layer
```python
# ✅ Allowed
from dataclasses import dataclass
from typing import Protocol
from gmail_flow.domain.entities import Email
from gmail_flow.domain.value_objects import EmailAddress

# ❌ Forbidden
from gmail_flow.infrastructure import GmailApiClient
from google.oauth2 import credentials
```

### Infrastructure Layer
```python
# ✅ Allowed
from gmail_flow.domain.entities import Email
from gmail_flow.application.ports import IGmailClient
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

# ❌ Forbidden
# None - Infrastructure can import from anywhere
```

## Testing Conventions

For complete testing conventions including test structure, naming patterns, and assertion guidelines, see:
- `.clinerules/core/testing-strategy.md`

## Python-Specific Best Practices

### Use dataclasses for data structures
```python
from dataclasses import dataclass

@dataclass(frozen=True)
class EmailAddress:
    """Value object should be immutable"""
    local: str
    domain: str
```

### Use Protocols for ports
```python
from typing import Protocol

class IGmailClient(Protocol):
    """Port defining Gmail operations"""
    
    def fetch_messages(self, max_results: int = 10) -> list[Email]:
        ...
```

### Use property decorators for computed values
```python
@dataclass(frozen=True)
class EmailAddress:
    local: str
    domain: str
    
    @property
    def full_address(self) -> str:
        return f"{self.local}@{self.domain}"
```

### Use context managers for resources
```python
from contextlib import contextmanager

@contextmanager
def gmail_client_context(credentials):
    """Context manager for Gmail client lifecycle"""
    client = GmailApiClient(credentials)
    try:
        yield client
    finally:
        client.close()
```
