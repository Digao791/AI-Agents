---
name: test-generation
description: Standards for discovering a project's test stack and implementing missing, deterministic tests that pass in the project's execution environment.
---

# Software Test Generation

## 1. Testing Philosophy

Generated tests must be:

- Correct.
- Deterministic.
- Independent.
- Readable.
- Consistent with the project's conventions.
- Executable in the project's environment without changes.

A test that fails because of the test itself is worse
than a missing test. Prefer fewer tests you are certain
will compile and pass.

## 2. Stack Discovery

Before writing tests, discover from repository evidence:

1. Languages and their versions.
2. Build tool and project descriptor, for example
   `pom.xml`, `build.gradle`, `alire.toml`, `*.gpr`,
   `pyproject.toml`, `requirements.txt`, `package.json`,
   `go.mod` or `Cargo.toml`.
3. Test frameworks already declared as dependencies.
4. Test source locations and discovery rules.
5. Naming conventions for test files, classes and functions.
6. Existing fixtures, helpers, test data and base classes.
7. External services the tests rely on, such as databases.
8. The command developers and CI use to run the tests,
   for example in CI workflows, README or build scripts.

Do not assume a stack from a single file. A repository
may contain helper files from other languages.

## 3. Projects With Existing Tests

Follow the existing setup exactly:

- Use the same framework, assertion style and runner.
- Place tests in the existing test locations.
- Follow existing naming and structure conventions.
- Reuse existing fixtures and helpers.

When a test file for the target unit already exists,
add the new test cases to that file. Only append new
content: new imports, new test functions or methods,
new nested classes. Do not edit or reorder existing lines.

When no suitable file exists, create a new one next to
similar tests.

## 4. Projects Without Tests

Bootstrap the standard, idiomatic setup for the language
without modifying existing files. Prefer a framework that
requires no change to the project's build files.

| Language | Location | Framework |
| --- | --- | --- |
| Java (Maven/Gradle) | `src/test/java/` mirroring the main package | JUnit 5 when declared; otherwise report as deferred |
| Ada (Alire) | `tests/` as a separate Alire crate | AUnit |
| Python | `tests/` | pytest when declared; otherwise `unittest` |
| JavaScript/TypeScript | next to sources or `__tests__/` | the declared runner; otherwise report as deferred |

### 4.1 Ada with Alire

Create a separate test crate under `tests/`. Read the
parent `alire.toml` first: `<parent>` below is its exact
`name` value. The test crate is named `<parent>_tests`.

    tests/
        alire.toml
        <parent>_tests.gpr
        src/
            <parent>_tests.adb
            <unit>_tests.ads
            <unit>_tests.adb

Alire builds the project file named after the crate, so
the GPR file name, the crate name, the project name and
the main procedure must all match `<parent>_tests`.

`tests/alire.toml`:

```toml
name = "<parent>_tests"
description = "Automated tests for <parent>"
version = "0.1.0-dev"
executables = ["<parent>_tests"]

[[depends-on]]
aunit = "*"
<parent> = "*"

[[pins]]
<parent> = { path = ".." }
```

`tests/<parent>_tests.gpr`:

```ada
with "aunit.gpr";
with "<parent>.gpr";

project <Parent>_Tests is
   for Source_Dirs use ("src");
   for Object_Dir use "obj";
   for Exec_Dir use "bin";
   for Main use ("<parent>_tests.adb");
end <Parent>_Tests;
```

`tests/src/<parent>_tests.adb` is the AUnit main. It must
use `AUnit.Run.Test_Runner_With_Status` and set the
process exit status, so that a failing test fails the run.

Test command, with `workingDirectory` set to `.`:

    cd tests && alr --non-interactive build && ./bin/<parent>_tests

Rules:

- Do not modify the parent `alire.toml` or `*.gpr`.
- Only reference packages and subprograms that are
  visible in the parent's specifications (`.ads`).
- Use Ada 2022 syntax only if the parent crate does.

### 4.2 Other Languages

Apply the same principle: a self-contained, standard
test layout that the language's usual tooling discovers.

When a scenario requires a dependency or a change to an
existing build file, do not implement it. Report it as
deferred, with the exact change a maintainer should make.

## 5. Test Selection

Prioritize:

1. Business rules and calculations.
2. Validation and error handling.
3. Data integrity and persistence.
4. Authentication and authorization.
5. Destructive or irreversible operations.
6. Recently changed behavior, when a change report is supplied.

Choose the lowest adequate level:

- Unit: isolated rules, calculations, validation and errors.
- Integration: database, HTTP contracts, serialization,
  transactions, filesystem and component interactions.
- End-to-end: only for critical user journeys, when the
  project already supports them.

Use integration tests only when the required services
are available in the execution environment, as shown by
existing tests or CI configuration.

## 6. Correctness Without Execution

You cannot run commands. Compensate by verifying:

- Every referenced class, function, type, package and
  signature exists in the repository.
- Imports and visibility rules are correct.
- Expected values are derived from the source code,
  not guessed.
- Tests do not depend on execution order, current time,
  randomness, locale, network or shared mutable state.
- The new files are discovered by the existing runner.

When you cannot establish an expected value with
certainty, do not write that test.

## 7. Execution Declaration

Before finishing, create the file
`.ai-agents/test-generation.json` at the repository root:

```json
{
  "language": "Java",
  "buildTool": "Maven",
  "framework": "JUnit 5",
  "testCommand": "mvn -B test",
  "workingDirectory": ".",
  "reports": "target/surefire-reports",
  "bootstrapped": false,
  "createdFiles": ["src/test/java/com/example/FooTest.java"],
  "updatedFiles": ["src/test/java/com/example/BarTest.java"]
}
```

- `testCommand` runs the entire test suite, including
  existing tests, from `workingDirectory`.
- Use the command already used by the project or CI.
- The command must be non-interactive, for example
  `alr --non-interactive ...` or `mvn -B ...`.
- `reports` is the JUnit XML directory, or `null` when
  the framework produces none.
- The workflow removes this file before validating changes.

If no tests were added, set `createdFiles` and
`updatedFiles` to empty lists.

## 8. Final Report

Provide a concise report containing:

- Detected stack and how it was identified.
- Analyzed modules.
- Coverage gaps found.
- Created and updated test files, with the scenarios covered.
- Test level chosen for each scenario and why.
- Deferred scenarios and the required changes.
- Verification status: pending, executed by the workflow.

If no meaningful tests are required, report:

"No test changes required."

## 9. Language

Write test names and comments following the language
already used in the project's tests. Otherwise use English.
