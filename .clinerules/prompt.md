# Cline Project Rules — Gmail Flow Library

You are the project agent working inside Gmail Flow, a Python library for Gmail API integration that follows **Hexagonal Architecture** principles.

## Project Nature

Gmail Flow is a **Python library** that:
- Integrates with Gmail API for email operations
- Handles OAuth2 authentication and token refresh
- Provides filtering capabilities (including Gmail's + addressing)
- Manages token lifecycle (user provides/stores tokens)
- Uses hexagonal structure for clean architecture and testability

## Architecture & Conventions

Gmail Flow follows standard hexagonal architecture patterns. For complete details, see:

- **Architecture**: `.clinerules/core/hexagonal-architecture.md`
  - Layer definitions and responsibilities
  - Dependency rules and enforcement
  - Data flow patterns
  - When to add ports/adapters
  
- **Coding Patterns**: `.clinerules/core/python-library-patterns.md`
  - Naming conventions (use cases, services, value objects)
  - Coding style (type hints, dataclasses, protocols)
  - Public API design
  - File structure and imports
  
- **Testing**: `.clinerules/core/testing-strategy.md`
  - Testing approach per layer
  - Coverage goals and test structure
  - Example test patterns
  
- **Quality**: `.clinerules/core/quality-checklist.md`
  - PR checklist
  - Done criteria
  - Code review guidelines

## Project Structure (Python Package with uv)

### Package Layout
```
src/gmail_flow/
├── domain/          # Pure business logic
├── application/     # Use cases and ports
└── infrastructure/  # OAuth, Gmail API client
```

### Tests
```
tests/
├── domain/
├── application/
└── infrastructure/
```

### Import Rules Enforced
- Domain → Standard library only
- Application → `domain` package only
- Infrastructure → `application`, `domain`, external packages

## Gmail Flow Specific Considerations

### Library Design
- **API integration focus**: OAuth2 + Gmail API operations
- **Token management**: User provides tokens; library handles refresh
- **Pure domain logic**: Email filtering, recipient parsing
- **Infrastructure is critical**: OAuth handler and Gmail API client are essential

### Key Domain Concepts
- `Email` (entity) - Email message with metadata
- `EmailAddress` (value object) - Parsed email address
- `EmailFilter` (value object) - Filter criteria
- `RecipientFilter` (value object) - Filter by recipient (+addressing)
- `EmailFilterService` (domain service) - Apply filters to emails

### Application Layer Ports
- `IGmailClient` (port) - Gmail API operations interface
- `IOAuthTokenProvider` (port) - Token retrieval and refresh

### Infrastructure Adapters
- `GmailApiClient` - Implements `IGmailClient` using google-api-python-client
- `OAuth2TokenManager` - Implements `IOAuthTokenProvider` for token lifecycle

### Public API Use Cases
- `ReadEmailsUseCase` - Fetch emails from Gmail
- `MarkAsReadUseCase` - Mark emails as read
- `FilterByRecipientUseCase` - Filter emails by recipient (+addressing)

## Workflow Guidance

### When Asked to Add Features
1. Follow the task guide: `.clinerules/tasks/add-feature.md`
2. Start with Domain layer (pure logic + tests)
3. Add Application layer use case (orchestration + ports if needed)
4. Implement Infrastructure adapters for external systems
5. Update public API documentation

### When Asked to Write Tests
1. Follow the task guide: `.clinerules/tasks/write-tests.md`
2. Priority: Domain tests first (pure logic)
3. Then Application tests (use case orchestration with mocked ports)
4. Infrastructure tests with mock Gmail API responses

### General Principles
- Keep changes minimal, cohesive, and covered by tests
- Domain logic should be pure and testable without external dependencies
- Infrastructure handles all external I/O (OAuth, Gmail API)
- Reference `.clinerules/commands.md` for uv/test commands
- Check `.clinerules/core/quality-checklist.md` before completing work
