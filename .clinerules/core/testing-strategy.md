# Testing Strategy

This document defines the testing approach for hexagonal architecture Python libraries.

## Priority Order

1. **DomainTests** — Pure logic, edge cases, invariants
2. **ApplicationTests** — Use case orchestration, error handling
3. **InfrastructureTests** — Adapter mapping & integration with mocked APIs

## Domain Layer Tests

### Focus
- Pure business logic and domain rules
- Email parsing and validation
- Filtering logic (including + addressing)
- Invariant enforcement

### Approach
- Pure logic testing, deterministic
- Test against known values
- Cover special cases and edge cases
- No mocking needed - pure functions

### Example
```python
def test_email_address_parsing_with_plus_addressing():
    """Test parsing email with + addressing"""
    # Given: Email with + addressing
    address = "user+label@example.com"
    
    # When: Parse the address
    email_addr = EmailAddress.parse(address)
    
    # Then: Local part should include + suffix
    assert email_addr.local == "user+label"
    assert email_addr.domain == "example.com"
    assert email_addr.base_local == "user"
    assert email_addr.label == "label"


def test_email_filter_service_filters_by_recipient():
    """Test filtering emails by recipient"""
    # Given: List of emails with different recipients
    emails = [
        Email(id="1", recipients=[EmailAddress.parse("user+work@example.com")]),
        Email(id="2", recipients=[EmailAddress.parse("user+personal@example.com")]),
        Email(id="3", recipients=[EmailAddress.parse("other@example.com")]),
    ]
    filter_criteria = RecipientFilter(base_address="user@example.com", label="work")
    
    # When: Apply filter
    service = EmailFilterService()
    filtered = service.filter_by_recipient(emails, filter_criteria)
    
    # Then: Only matching emails returned
    assert len(filtered) == 1
    assert filtered[0].id == "1"
```

## Application Layer Tests

### Focus
- Use case orchestration
- Error handling and validation
- Integration of domain services
- Input/output transformation
- Port interactions (mocked)

### Approach
- Mock ports with pytest-mock or unittest.mock
- Test input validation
- Verify correct domain service calls
- Test error propagation

### Example
```python
from unittest.mock import Mock
import pytest


def test_read_emails_use_case_fetches_from_gmail():
    """Test ReadEmailsUseCase orchestrates Gmail client"""
    # Given: Mocked Gmail client
    mock_client = Mock(spec=IGmailClient)
    mock_client.fetch_messages.return_value = [
        Email(id="1", subject="Test", sender=EmailAddress.parse("test@example.com"))
    ]
    use_case = ReadEmailsUseCase(gmail_client=mock_client)
    
    # When: Execute use case
    result = use_case.execute(max_results=10)
    
    # Then: Client called and results returned
    mock_client.fetch_messages.assert_called_once_with(max_results=10)
    assert len(result) == 1
    assert result[0].id == "1"


def test_read_emails_use_case_handles_api_errors():
    """Test use case handles Gmail API errors"""
    # Given: Client that raises error
    mock_client = Mock(spec=IGmailClient)
    mock_client.fetch_messages.side_effect = EmailNotFoundError("API error")
    use_case = ReadEmailsUseCase(gmail_client=mock_client)
    
    # When/Then: Error propagated
    with pytest.raises(EmailNotFoundError):
        use_case.execute(max_results=10)
```

## Infrastructure Layer Tests

### Focus
- Adapter implementations
- Mapping between external formats and domain models
- OAuth2 token management
- Gmail API client integration
- Error handling from external systems

### Approach
- Use fakes/stubs for external systems
- Mock Gmail API responses
- Test OAuth2 token refresh flow
- Verify correct transformation of data
- Test error handling from external systems

### Example
```python
from unittest.mock import Mock, patch
import pytest


def test_gmail_api_client_fetches_messages():
    """Test GmailApiClient fetches and maps messages"""
    # Given: Mocked Gmail API service
    mock_service = Mock()
    mock_service.users().messages().list().execute.return_value = {
        "messages": [{"id": "123", "threadId": "456"}]
    }
    mock_service.users().messages().get().execute.return_value = {
        "id": "123",
        "payload": {
            "headers": [
                {"name": "Subject", "value": "Test Email"},
                {"name": "From", "value": "sender@example.com"},
            ]
        }
    }
    client = GmailApiClient(gmail_service=mock_service)
    
    # When: Fetch messages
    emails = client.fetch_messages(max_results=1)
    
    # Then: Domain entities returned
    assert len(emails) == 1
    assert emails[0].id == "123"
    assert emails[0].subject == "Test Email"


def test_oauth2_token_manager_refreshes_expired_token():
    """Test OAuth2TokenManager handles token refresh"""
    # Given: Expired credentials
    mock_creds = Mock()
    mock_creds.valid = False
    mock_creds.expired = True
    mock_creds.refresh_token = "refresh_token_123"
    
    manager = OAuth2TokenManager(credentials=mock_creds)
    
    # When: Get credentials
    with patch('google.auth.transport.requests.Request'):
        creds = manager.get_credentials()
    
    # Then: Token refreshed
    mock_creds.refresh.assert_called_once()
    assert creds == mock_creds


def test_gmail_api_client_maps_http_error_to_domain_error():
    """Test adapter maps Gmail API errors to domain errors"""
    # Given: Service that raises HttpError
    mock_service = Mock()
    from googleapiclient.errors import HttpError
    mock_response = Mock()
    mock_response.status = 404
    mock_service.users().messages().get().execute.side_effect = HttpError(
        resp=mock_response, content=b"Not found"
    )
    client = GmailApiClient(gmail_service=mock_service)
    
    # When/Then: Domain error raised
    with pytest.raises(EmailNotFoundError):
        client.fetch_email("nonexistent_id")
```

## Test Structure

### Organization
- Use Given/When/Then or Arrange/Act/Assert
- One test class per source class (optional, based on preference)
- Test file names match source file names with `test_` prefix

### Naming Convention
```python
def test_method_name_when_condition_expected_result():
    """Docstring explaining what is being tested"""
```

Examples:
- `test_email_address_parse_when_valid_format_returns_address()`
- `test_read_emails_use_case_when_no_results_returns_empty_list()`
- `test_oauth_token_manager_when_token_expired_refreshes_token()`

## Coverage Goals

- **Domain**: 100% for core logic
- **Application**: >90% for use cases
- **Infrastructure**: >80% for adapters

## Running Tests

```bash
# Run all tests
uv run pytest

# Run specific test suite
uv run pytest tests/domain/

# Run tests in parallel
uv run pytest -n auto

# Run with coverage
uv run pytest --cov=src/gmail_flow --cov-report=html

# Run specific test
uv run pytest tests/domain/test_email.py::test_email_address_parsing
```

## Test Quality Criteria

- All new functionality has tests
- Tests pass consistently
- Edge cases covered
- No test warnings
- Tests are deterministic (no flaky tests)
- Clear failure messages
- Fast execution (avoid slow integration tests in unit tests)

## Mocking Guidelines

### When to Mock
- External I/O (Gmail API, OAuth2 services)
- Ports in Application layer tests
- Time-dependent operations (use freezegun or similar)

### When NOT to Mock
- Domain layer logic (pure functions)
- Simple value objects
- Internal domain services

### Best Practices
```python
# Use pytest-mock for cleaner mocking
def test_with_pytest_mock(mocker):
    mock_client = mocker.Mock(spec=IGmailClient)
    mock_client.fetch_messages.return_value = []
    
# Or unittest.mock
from unittest.mock import Mock, patch

def test_with_unittest_mock():
    mock_client = Mock(spec=IGmailClient)
    mock_client.fetch_messages.return_value = []
```

## Fixtures

### Use pytest fixtures for common test data
```python
import pytest


@pytest.fixture
def sample_email():
    """Provide sample email for testing"""
    return Email(
        id="test_123",
        subject="Test Email",
        sender=EmailAddress.parse("sender@example.com"),
        recipients=[EmailAddress.parse("recipient@example.com")],
        date=datetime(2024, 1, 1),
        body="Test body",
        is_read=False
    )


@pytest.fixture
def mock_gmail_client(mocker):
    """Provide mocked Gmail client"""
    return mocker.Mock(spec=IGmailClient)
