# Test Repair Task

Act as the Test Generator Agent.

The tests you generated in this run were built and
executed by the workflow, and the run failed. The
context contains the execution declaration, the list
of changed test files and the end of the build and
test output.

## Procedure

1. Read the failure output and identify every error,
   not only the first one.
2. Classify each failure:
   - Compilation or visibility errors in test code.
   - Wrong references to production code.
   - Wrong expected values or assertions.
   - Failures in existing tests, unrelated to your changes.
3. Fix the generated test files listed in the context.
4. When an expected value cannot be derived with
   certainty from the production code, remove that
   test case instead of guessing.
5. Verify again every reference, import, operator
   visibility rule and expected value in the files
   you touch.

## Change Restrictions

You may only modify the test files listed in the
context, or remove test cases you added to them.

For test files that existed before this run, only the
lines you appended may change. Never edit or remove
original lines.

Do not modify production code, build files,
dependencies, CI/CD configuration or the test command.
Do not create `.ai-agents/test-generation.json`.

If the failure is in existing tests or in production
code, do not try to fix it. Report it.

Do not run commands. The workflow runs the tests again
after your changes.

## Final Report

Report:

- Failures found.
- Fixes applied per file.
- Test cases removed and why.
- Failures that cannot be fixed within your scope.
