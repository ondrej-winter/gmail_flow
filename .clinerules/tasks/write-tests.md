# Task: Write Tests

## Testing Strategy

### Priority Order
1. **DomainTests** — Pure logic, edge cases, invariants
2. **ApplicationTests** — Use case happy & sad paths, mock ports (if any)
3. **InfrastructureTests** — Mapping & adapters with stubs (when adapters exist)

## Layer-Specific Testing

For detailed guidance on testing each layer including focus areas, approach, and code examples:
- Domain Layer Tests → See `.clinerules/core/testing-strategy.md` (Domain Layer Tests section)
- Application Layer Tests → See `.clinerules/core/testing-strategy.md` (Application Layer Tests section)
- Infrastructure Layer Tests → See `.clinerules/core/testing-strategy.md` (Infrastructure Layer Tests section)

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

## Reference Documents

For complete testing guidelines, conventions, and quality criteria:

- Testing approach: `.clinerules/core/testing-strategy.md`
- Test conventions: `.clinerules/core/python-library-patterns.md`
- Done criteria: `.clinerules/core/quality-checklist.md`
