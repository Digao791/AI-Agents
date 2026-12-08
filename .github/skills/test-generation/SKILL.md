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

## 3. Test Organization

Organize tests by test type, then by functional area, so
the folder structure explains what each test verifies:

    <test root>/
        README.md
        unit_tests/
            <area>_tests/
        integration_tests/
            <area>_tests/
        functional_tests/
            <area>_tests/
        e2e_tests/

| Folder | Contains |
| --- | --- |
| `unit_tests/` | Isolated logic: rules, calculations, validation and error handling. No I/O, network, database or clock. |
| `integration_tests/` | Components working with real dependencies: database, filesystem, HTTP, serialization, transactions. |
| `functional_tests/` | One feature's behavior through its public entry points, checked against expected results. |
| `e2e_tests/` | Complete user journeys through the running application. |

- `<area>` is the production module, package or feature
  under test, in the project's naming style, for example
  `config_tests/`, `controllers_tests/`, `search_tests/`.
- Create only the type folders that receive tests.
  Do not create empty folders.
- Start every test file with a short comment stating
  what it covers.
- When bootstrapping, create `<test root>/README.md`
  explaining the layout, each folder's purpose and the
  command that runs the tests.

The test root depends on the language:

| Language | Test root | Notes |
| --- | --- | --- |
| Ada (Alire) | `tests/src/` | The test crate's GPR uses `src/**`. |
| Python | `tests/` | With `unittest`, add `__init__.py` to every folder so discovery finds them. |
| Java/Kotlin | `src/test/java/<base package>/` | Folders are packages, for example `com.example.unit_tests.config_tests`. Test through public APIs. |
| JavaScript/TypeScript | `__tests__/` or `tests/` | Keep the runner's file suffix, for example `.test.ts`. |

When the project already organizes its tests differently,
follow the existing organization instead. Never move or
rename existing test files.

## 4. Projects With Existing Tests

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
similar tests, or in the matching type and area folder
from section 3.

## 5. Projects Without Tests

Bootstrap the standard, idiomatic setup for the language
without modifying existing files. Prefer a framework that
requires no change to the project's build files.

| Language | Setup | Framework |
| --- | --- | --- |
| Java (Maven/Gradle) | `src/test/java/` | JUnit 5 when declared; otherwise report as deferred |
| Ada (Alire) | `tests/` as a separate Alire crate | AUnit |
| Python | `tests/` | pytest when declared; otherwise `unittest` |
| JavaScript/TypeScript | `__tests__/` or `tests/` | the declared runner; otherwise report as deferred |

Lay out the tests as described in section 3.

### 5.1 Ada with Alire

Create a separate test crate under `tests/`. Read the
parent `alire.toml` first: `<parent>` below is its exact
`name` value. The test crate is named `<parent>_tests`.

    tests/
        alire.toml
        <parent>_tests.gpr
        README.md
        src/
            <parent>_tests.adb
            <parent>_suite.ads
            <parent>_suite.adb
            unit_tests/
                <unit>_tests/
                    <unit>_tests.ads
                    <unit>_tests.adb
            integration_tests/
                <area>_tests/
                    ...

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
   for Source_Dirs use ("src/**");
   for Object_Dir use "obj";
   for Exec_Dir use "bin";
   for Main use ("<parent>_tests.adb");
end <Parent>_Tests;
```

Use the following AUnit templates. In AUnit,
`Test_Runner_With_Status` is a generic function declared
inside `AUnit.Run`; it is not a child unit. Never write
`with AUnit.Run.Test_Runner_With_Status;`.

`tests/src/<parent>_tests.adb`, the main procedure. It sets
the exit status so that a failing test fails the run:

```ada
with Ada.Command_Line;
with AUnit;
with AUnit.Reporter.Text;
with AUnit.Run;
with <Parent>_Suite;

procedure <Parent>_Tests is
   function Run is new AUnit.Run.Test_Runner_With_Status
     (<Parent>_Suite.Suite);

   Reporter : AUnit.Reporter.Text.Text_Reporter;
   use type AUnit.Status;
begin
   if Run (Reporter) = AUnit.Success then
      Ada.Command_Line.Set_Exit_Status (Ada.Command_Line.Success);
   else
      Ada.Command_Line.Set_Exit_Status (Ada.Command_Line.Failure);
   end if;
end <Parent>_Tests;
```

`tests/src/<parent>_suite.ads` and `.adb`, which register
every test case:

```ada
with AUnit.Test_Suites;

package <Parent>_Suite is
   function Suite return AUnit.Test_Suites.Access_Test_Suite;
end <Parent>_Suite;
```

```ada
with AUnit.Simple_Test_Cases; use AUnit.Simple_Test_Cases;
with AUnit.Test_Suites;       use AUnit.Test_Suites;
with <Unit>_Tests;

package body <Parent>_Suite is

   function Suite return Access_Test_Suite is
      Result : constant Access_Test_Suite := new Test_Suite;
   begin
      Result.Add_Test (Test_Case_Access'(new <Unit>_Tests.Test));
      return Result;
   end Suite;

end <Parent>_Suite;
```

`tests/src/<unit>_tests.ads` and `.adb`, one test case
per production package:

```ada
with AUnit;
with AUnit.Test_Cases;

package <Unit>_Tests is

   type Test is new AUnit.Test_Cases.Test_Case with null record;

   overriding procedure Register_Tests (T : in out Test);

   overriding function Name (T : Test) return AUnit.Message_String;

end <Unit>_Tests;
```

```ada
with AUnit.Assertions; use AUnit.Assertions;
with <Unit>;

package body <Unit>_Tests is

   procedure Test_Example
     (T : in out AUnit.Test_Cases.Test_Case'Class)
   is
      pragma Unreferenced (T);
   begin
      Assert (<condition>, "<failure message>");
   end Test_Example;

   overriding procedure Register_Tests (T : in out Test) is
      use AUnit.Test_Cases.Registration;
   begin
      Register_Routine (T, Test_Example'Access, "<scenario>");
   end Register_Tests;

   overriding function Name (T : Test) return AUnit.Message_String is
      pragma Unreferenced (T);
   begin
      return AUnit.Format ("<Unit>");
   end Name;

end <Unit>_Tests;
```

Test command, with `workingDirectory` set to `.`:

    cd tests && alr --non-interactive build && ./bin/<parent>_tests

Rules:

- `Source_Dirs` must be `("src/**")` so every type and
  area subfolder is compiled.
- Operators of a type are not visible through `with`
  alone. For every type compared or combined with an
  operator (`=`, `/=`, `<`, `+`, ...) in a test, add
  `use type <Package>.<Type>;` in the test body, for
  example `use type Grid.Tile;` and `use type Grid.Position;`.
  Record and array types declared in other packages need
  this too. `use <Package>;` is also acceptable.
- Ada unit names must be unique across all subfolders.
- Do not modify the parent `alire.toml` or `*.gpr`.
- Only reference packages and subprograms that are
  visible in the parent's specifications (`.ads`).
- Use Ada 2022 syntax only if the parent crate does.

### 5.2 Other Languages

Apply the same principle: a self-contained, standard
test layout that the language's usual tooling discovers.

When a scenario requires a dependency or a change to an
existing build file, do not implement it. Report it as
deferred, with the exact change a maintainer should make.

## 6. Test Selection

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

## 7. Correctness Without Execution

You cannot run commands. Compensate by verifying:

- Every referenced class, function, type, package and
  signature exists in the repository.
- Imports and visibility rules are correct, including
  operator visibility (for example `use type` in Ada).
- Expected values are derived from the source code,
  not guessed.
- Tests do not depend on execution order, current time,
  randomness, locale, network or shared mutable state.
- The new files are discovered by the existing runner.

When you cannot establish an expected value with
certainty, do not write that test.

## 8. Execution Declaration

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

## 9. Final Report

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

## 10. Language

Write test names and comments following the language
already used in the project's tests. Otherwise use English.
