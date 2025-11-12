# Quality Checklist & Done Criteria

This document defines code quality standards and completion criteria for Python library development.

## PR Checklist

### Before Submitting
- [ ] Layer boundaries respected (imports checked)
- [ ] Use cases expose `execute()` methods
- [ ] No external packages in Domain/Application (except stdlib in Application)
- [ ] Tests: unit tests at appropriate layer(s)
- [ ] Public APIs documented with docstrings
- [ ] All tests pass: `uv run pytest`
- [ ] Pre-commit checks pass: `pre-commit run --all-files`

### Code Quality
- [ ] No linting errors: `uv run ruff check .`
- [ ] Code formatted: `uv run ruff format .`
- [ ] Deterministic, pure functions where possible
- [ ] Edge cases handled (e.g., + addressing parsing)
- [ ] Error cases covered with tests

### Documentation
- [ ] Public API changes documented
- [ ] Usage examples provided where helpful
- [ ] README updated if adding major functionality
- [ ] Example scripts updated if feature is user-facing

## Done Criteria

A task is considered complete when:

1. **No linting errors**
   - Run: `uv run ruff check .`
   - All issues resolved
   - No warnings

2. **Code is properly formatted**
   - Run: `uv run ruff format .`
   - Consistent style throughout

3. **All tests pass**
   - Run: `uv run pytest`
   - Unit tests at appropriate layers
   - No test warnings or flaky tests
   - Tests are deterministic

4. **No forbidden imports in core layers**
   - Domain Layer: stdlib only
   - Application Layer: stdlib + `domain` package only
   - Infrastructure Layer: May import external packages

5. **New code has unit tests at appropriate layer**
   - Domain Layer: 100% coverage for business logic
   - Application Layer: >90% coverage for use cases
   - Infrastructure Layer: >80% coverage for adapters

6. **Public APIs are documented**
   - All public types have docstrings
   - Parameters and return values described
   - Raised exceptions documented
   - Usage examples provided where helpful

7. **Pre-commit checks pass**
   - Run: `pre-commit run --all-files`
   - All automated checks pass

8. **Edge cases covered**
   - Boundary values tested
   - Error conditions handled
   - Special cases documented (e.g., + addressing)

## Code Review Focus Areas

When reviewing code, pay special attention to:

1. **Architecture compliance**
   - Correct layer placement
   - No dependency violations
   - Proper use of ports/adapters

2. **Code quality**
   - Pure functions in Domain Layer
   - Thin orchestration in Application Layer
   - Clear, readable code

3. **Testing**
   - Appropriate test coverage
   - Meaningful test names
   - Clear assertions

4. **Documentation**
   - Public API documentation
   - Code comments for complex logic
   - Updated README/guides
