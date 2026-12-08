# Test Generation Task

Act as the Test Generator Agent.

Analyze the current project and implement the missing
automated tests that provide the most value.

## Instructions

Follow:

- General AI-Agents instructions.
- Test Generator Agent instructions.
- Test Generation Skill.

## Procedure

1. Discover the languages, build tools and test frameworks.
2. Inspect existing tests, conventions and fixtures.
3. Inspect production code and identify untested behavior.
4. Analyze the supplied change report, if available.
5. Select the highest-value scenarios and test levels.
6. Append tests to existing test files or create new ones,
   organized by test type and area as defined in the skill.
7. Bootstrap a standard test setup if the project has none.
8. Verify references, imports and expected values.
9. Write the execution declaration.

## Change Restrictions

You may only:

- Create new files in test locations.
- Append new content to existing test files.
- Create `.ai-agents/test-generation.json`.

Do not modify:

- Application source code.
- Existing test lines.
- Dependencies and build files.
- Infrastructure configuration.
- CI/CD workflows.

Do not run commands, perform Git operations or
publish pull requests. The workflow executes the
declared test command and validates the result.

## Quality Requirements

Every generated test must compile and pass in the
project's execution environment. Do not write a test
whose expected result you cannot derive from the code.

If no meaningful tests are required, finish without
modifying any files.

## Final Report

Report:

- Detected stack.
- Coverage gaps.
- Created files.
- Updated files.
- Deferred scenarios.
- Verification status.
