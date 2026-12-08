# Test Report Task

Act as the Test Reporter Agent.

Catalogue the project's existing automated tests so the
workflow can publish a test report.

## Instructions

Follow:

- General AI-Agents instructions.
- Test Reporter Agent instructions.
- Test Report Skill.

## Procedure

1. Discover the languages, build tools and test frameworks.
2. Find the command developers and CI use to run the tests,
   and where the runner writes machine-readable results.
3. List the production modules and their source files.
4. Find every test file and every registered test case.
5. For each test, read its code and write its catalog entry.
6. Compare the tests with the production code and list
   the gaps, highest risk first.
7. Write `.ai-agents/test-report.json`.

## Language

Write every human-readable field (`description`,
`covers`, `steps`, gap `title` and `detail`) in
English. Keep identifiers, file paths and
code exactly as they appear in the repository.

## Change Restrictions

You may only create `.ai-agents/test-report.json`.
Do not modify any other file. Do not run commands,
perform Git operations or publish anything.

## Final Report

Report:

- Detected stack and test command.
- Number of tests per type.
- Tests you could not classify or describe, and why.
