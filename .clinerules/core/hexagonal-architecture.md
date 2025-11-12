# Hexagonal Architecture (Ports & Adapters)

This document defines the architectural principles for hexagonal architecture in Python libraries.

## Layer Definitions

### Domain Layer
- **Purpose**: Pure business logic and domain rules
- **Contains**: Entities, value objects, domain services, domain errors
- **Dependencies**: Python standard library only
- **Characteristics**: Pure functions, no I/O, no external dependencies

### Application Layer
- **Purpose**: Orchestrates domain logic, defines public API, specifies ports
- **Contains**: Use cases (application services), ports (Protocol classes)
- **Dependencies**: `domain` package only
- **Characteristics**: Thin orchestration layer, exposes library's public API

### Infrastructure Layer
- **Purpose**: Adapters implementing ports for external systems
- **Contains**: Gmail API client, OAuth2 manager, external service implementations
- **Dependencies**: `application` + `domain` + external packages
- **Characteristics**: Critical for Gmail Flow (handles all external I/O)

## Dependency Rules

```
Infrastructure → Application → Domain
                              ↑
                         stdlib only
```

**Allowed Dependencies:**
- Domain → Python standard library only
- Application → stdlib + `domain` package
- Infrastructure → stdlib + `domain` + `application` + external packages

**Forbidden:**
- Domain importing Application or Infrastructure
- Domain importing external packages (google-api-python-client, etc.)
- Application importing Infrastructure
- Application importing external packages

**Enforcement:**
- Import linting with ruff
- Code review
- pyproject.toml package structure

## Data Flow

### For Gmail Flow (API Integration)
```
Public API (Application Layer)
        ↓
    Use Cases
        ↓
    Port (Protocol) ← Adapter (Infrastructure)
        ↓                    ↓
    Domain Services    Gmail API / OAuth2
        ↓
    Domain Entities & Value Objects
```

### Example: Reading Emails
```python
# Application Layer
ReadEmailsUseCase → IGmailClient (port)
                           ↑
                           |
# Infrastructure Layer
                    GmailApiClient (adapter)
                           ↓
                    Google Gmail API
```

## Design Principles

1. **Domain is pure**: All business logic lives here, no external dependencies
2. **Application defines contracts**: Ports (Protocol classes) specify interfaces
3. **Infrastructure implements contracts**: Adapters connect to external systems
4. **Tests are comprehensive**: Each layer tested independently

## When to Add Ports/Adapters

**Add ports/adapters when you need:**
- External I/O (Gmail API, OAuth2, file storage)
- Multiple implementations (mock for tests, real for production)
- Integration with third-party services
- Swappable backends

**Gmail Flow Examples:**
- `IGmailClient` port → `GmailApiClient` adapter (Gmail API)
- `IOAuthTokenProvider` port → `OAuth2TokenManager` adapter (OAuth2 flow)

## Error Handling

- **Domain** defines `DomainError` for business rule violations
  ```python
  class DomainError(Exception):
      """Base exception for domain errors"""
  
  class InvalidEmailAddressError(DomainError):
      """Raised when email address format is invalid"""
  ```

- **Application** may wrap or extend domain errors
  ```python
  class ApplicationError(Exception):
      """Base exception for application layer"""
  
  class EmailNotFoundError(ApplicationError):
      """Raised when email cannot be found"""
  ```

- **Infrastructure** maps external errors → domain/application errors
  ```python
  def fetch_email(self, message_id: str) -> Email:
      try:
          response = self.gmail_service.users().messages().get(...)
      except HttpError as e:
          if e.resp.status == 404:
              raise EmailNotFoundError(f"Email {message_id} not found")
          raise
  ```

## Python-Specific Patterns

### Ports (Protocol Classes)
```python
from typing import Protocol

class IGmailClient(Protocol):
    """Port for Gmail API operations"""
    
    def fetch_messages(self, max_results: int = 10) -> list[Email]:
        """Fetch messages from Gmail"""
        ...
    
    def mark_as_read(self, message_id: str) -> None:
        """Mark a message as read"""
        ...
```

### Value Objects (dataclasses)
```python
from dataclasses import dataclass

@dataclass(frozen=True)
class EmailAddress:
    """Value object for email addresses"""
    local: str
    domain: str
    
    @property
    def full_address(self) -> str:
        return f"{self.local}@{self.domain}"
    
    @classmethod
    def parse(cls, address: str) -> "EmailAddress":
        """Parse email address string"""
        local, domain = address.split("@")
        return cls(local=local, domain=domain)
```

### Entities
```python
from dataclasses import dataclass
from datetime import datetime

@dataclass
class Email:
    """Entity representing an email message"""
    id: str
    subject: str
    sender: EmailAddress
    recipients: list[EmailAddress]
    date: datetime
    body: str
    is_read: bool = False
```

## Evolution

As Gmail Flow grows, the architecture can accommodate:
- **More operations**: Add use cases in Application layer
- **Additional filters**: Extend Domain layer services
- **Caching**: Add caching adapter in Infrastructure
- **Alternative APIs**: Implement new adapters for different email providers
- **Batch operations**: Add batch processing use cases

The hexagonal structure provides organization and extensibility without premature complexity.
