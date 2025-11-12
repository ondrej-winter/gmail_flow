# Task: Add Feature to Library

## Inputs
- Feature description (what calculation or API to add)
- Acceptance criteria (expected behavior, edge cases)

## Steps

### 1. Domain Layer
- Add/extend entities, value objects, or domain services
- Write unit tests first (TDD approach recommended)
- Ensure all calculations are pure and deterministic
- Handle edge cases (e.g., + addressing parsing, invalid email formats)

### 2. Application Layer
- Create or update use case with `execute()` method
- Keep orchestration logic thin and focused
- If external I/O is needed (rare), define a port protocol
- Write tests for use case orchestration and error handling

### 3. Infrastructure Layer (Optional)
- Only add if truly needed (caching, persistence, alternative algorithms)
- Implement adapter for each port
- Add mapping between external formats and domain models
- Test adapters with fakes/stubs

### 4. Documentation
- Document all public APIs with docstrings
- Include parameter descriptions and return values
- Add usage examples where helpful
- Update README if adding major functionality

### 5. Demo (Optional)
- Update example scripts to showcase new feature
- Keep examples clear and illustrative

## Example: Adding Email Filtering by Subject

```
1. Domain:
   - Create SubjectFilter value object
   - Add filter_by_subject to EmailFilterService
   - Write comprehensive tests

2. Application:
   - Create FilterBySubjectUseCase
   - Test orchestration

3. Infrastructure:
   - Not needed (pure filtering logic)

4. Documentation:
   - Document SubjectFilter type
   - Document FilterBySubjectUseCase
   - Add usage example to README

5. Demo:
   - Add filtering example to examples/filter_emails.py
```

## Reference Documents

- Architecture patterns: `.clinerules/core/hexagonal-architecture.md`
- Coding conventions: `.clinerules/core/python-library-patterns.md`
- Testing approach: `.clinerules/core/testing-strategy.md`
- Done criteria: `.clinerules/core/quality-checklist.md`
