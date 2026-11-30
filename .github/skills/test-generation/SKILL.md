---
name: test-generation
description: Identify missing software tests and implement focused new tests.
---

# Test Generation

## Procedure
1. Inspect project structure, production behavior, existing tests, test discovery configuration and supplied changes. Recent changes influence priority but do not limit analysis.
2. Identify uncovered behavior, failure paths, boundaries and regression risks. Prioritize authentication, data integrity, financial calculations, destructive operations and new behavior.
3. Choose the lowest adequate test level:
   - Unit: isolated rules, calculations, validation and error handling.
   - Integration: database, HTTP contracts, serialization, authentication, transactions, filesystem and component interactions.
   - End-to-end: critical user journeys crossing application layers.
4. Combine levels only when they cover distinct risks. Reuse existing fixtures and frameworks; avoid unnecessary mocks and brittle implementation assertions. Tests must be deterministic, independent and discoverable by the existing runner.
5. Create new files only. If a scenario needs unavailable infrastructure, dependency changes or edits to existing files, report it as deferred rather than bypassing restrictions.
6. Review the resulting files for scope and meaningful assertions. Do not run commands unless explicitly authorized.

## Report
List analyzed modules, coverage gaps, created files, test levels, scenarios and deferred items. Explain why each selected level is appropriate. State verification as pending unless actual results were provided. If no changes are needed, explain why.
