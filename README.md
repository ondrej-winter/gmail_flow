# Gmail Flow

A Python library for Gmail API integration with OAuth2 authentication and powerful email filtering capabilities, including support for Gmail's + addressing feature.

## Features

- 📧 **Gmail API Integration**: Read emails and mark them as read
- 🔐 **OAuth2 Authentication**: Automatic token refresh using refresh tokens
- 🏷️ **+ Addressing Support**: Filter emails by + labels (e.g., `user+work@example.com`)
- 🔍 **Flexible Filtering**: Filter by sender, recipient, subject, date range, and read status
- 🏗️ **Clean Architecture**: Hexagonal architecture for maintainability and testability
- 🧪 **Well Tested**: Comprehensive test coverage

## Installation

This is a local module. Install dependencies using uv:

```bash
uv sync
```

## Quick Start

### 1. Set Up Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Gmail API
4. Create OAuth 2.0 credentials (Desktop app)
5. Download the credentials and note your `client_id` and `client_secret`

### 2. Generate Refresh Token

Run the token generation script:

```bash
uv run python scripts/generate_token.py
```

This will open your browser for OAuth consent and generate a refresh token.

### 3. Configure Environment Variables

Create a `.env` file:

```bash
cp .env.example .env
```

Edit `.env` and add your credentials:

```
GMAIL_CLIENT_ID=your_client_id_here
GMAIL_CLIENT_SECRET=your_client_secret_here
GMAIL_REFRESH_TOKEN=your_refresh_token_here
```

### 4. Use the Library

```python
import os
from gmail_flow import (
    ReadEmailsUseCase,
    FilterEmailsUseCase,
    GmailApiClient,
    OAuth2TokenManager,
    RecipientFilter,
    SenderFilter,
)

# Load credentials from environment
client_id = os.getenv("GMAIL_CLIENT_ID")
client_secret = os.getenv("GMAIL_CLIENT_SECRET")
refresh_token = os.getenv("GMAIL_REFRESH_TOKEN")

# Initialize OAuth2 token manager
token_manager = OAuth2TokenManager(
    client_id=client_id,
    client_secret=client_secret,
    refresh_token=refresh_token,
)
gmail_client = GmailApiClient(token_manager)

# Read emails
read_use_case = ReadEmailsUseCase(gmail_client)
emails = read_use_case.execute(max_results=50)

# Filter by + addressing
filter_use_case = FilterEmailsUseCase()
recipient_filter = RecipientFilter(
    base_address="shared@example.com",
    label="user1"  # Filters for shared+user1@example.com
)
filtered_emails = filter_use_case.execute(
    emails=emails,
    filters=[recipient_filter]
)

# Mark emails as read
from gmail_flow import MarkAsReadUseCase
mark_read_use_case = MarkAsReadUseCase(gmail_client)
for email in filtered_emails:
    mark_read_use_case.execute(email.id)
```

## Email Filtering

### Recipient Filter (+ Addressing)

```python
from gmail_flow import RecipientFilter

# Filter for specific label
filter_obj = RecipientFilter(
    base_address="shared@example.com",
    label="work"  # Matches shared+work@example.com
)

# Filter for any email to base address (any label or no label)
filter_obj = RecipientFilter(base_address="shared@example.com")
```

### Sender Filter

```python
from gmail_flow import SenderFilter

# Exact match
filter_obj = SenderFilter(
    sender_address="boss@company.com",
    exact_match=True
)

# Partial match (e.g., all from @company.com)
filter_obj = SenderFilter(
    sender_address="company.com",
    exact_match=False
)
```

### Date Range Filter

```python
from gmail_flow import DateRangeFilter
from datetime import datetime

filter_obj = DateRangeFilter(
    start_date=datetime(2024, 1, 1),
    end_date=datetime(2024, 1, 31)
)
```

### Subject Filter

```python
from gmail_flow import SubjectFilter

# Match any keyword
filter_obj = SubjectFilter(
    keywords=["meeting", "urgent"],
    match_all=False  # Any keyword matches
)

# Match all keywords
filter_obj = SubjectFilter(
    keywords=["project", "update"],
    match_all=True  # All keywords must be present
)
```

### Read Status Filter

```python
from gmail_flow import ReadStatusFilter

# Unread emails only
filter_obj = ReadStatusFilter(is_read=False)

# Read emails only
filter_obj = ReadStatusFilter(is_read=True)
```

### Combining Filters

```python
filters = [
    RecipientFilter(base_address="shared@example.com", label="work"),
    SenderFilter(sender_address="company.com", exact_match=False),
    ReadStatusFilter(is_read=False),
    DateRangeFilter(start_date=datetime(2024, 1, 1))
]

filtered_emails = filter_use_case.execute(emails=emails, filters=filters)
```

## Architecture

Gmail Flow follows hexagonal architecture:

- **Domain Layer**: Pure business logic (email entities, filters, filtering service)
- **Application Layer**: Use cases and ports (interfaces)
- **Infrastructure Layer**: Gmail API client and OAuth2 token manager

## Development

### Running Tests

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=src/gmail_flow --cov-report=html

# Run specific test file
uv run pytest tests/test_email_address.py
```

### Code Quality

```bash
# Run linting and formatting checks
uv run ruff check .

# Auto-fix issues
uv run ruff check --fix .

# Format code
uv run ruff format .
```

## License

MIT License

## Contributing

Contributions are welcome! Please ensure all tests pass and code is properly formatted before submitting a PR.
