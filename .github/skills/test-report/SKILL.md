---
name: test-report
description: Standards for cataloguing a project's existing tests (description, type, modules, gaps) in the JSON format the test-report workflow merges with real test results and renders as an HTML report.
---

# Test Report Catalog

## 1. What the Catalog Is For

The workflow builds a report from three sources:

| Source | Supplies |
| --- | --- |
| Your catalog | Test descriptions, types, modules, gaps, test command |
| The test run | Pass, fail or skip, duration, failure messages |
| Coverage tool (optional) | Line coverage per module |

Your catalog never contains results. If you write a
status, a duration or a coverage figure, it is ignored.

## 2. Discovery

Before writing the catalog, find from repository evidence:

1. Languages, build tool and test framework.
2. The command that builds and runs the whole suite,
   exactly as CI or the README runs it.
3. Where the runner writes machine-readable results
   (JUnit XML, AUnit XML). Leave `reports` empty when it
   only prints to the console.
4. Every test file, and how test cases are registered
   (for AUnit: `Register_Tests` and `Register_Routine`;
   for JUnit: `@Test`; for pytest: `test_*` functions).

A test that exists in a file but is not registered in
any suite does not run. Catalogue it and add a gap.

## 3. Modules

A module is a production unit a reviewer recognises:
an Ada package, a Java package or class group, a Python
package. Use the project's own names.

- `id`: the name as written in code, for example `Q_Learning`.
- `description`: what it does, in at most eight words.
- `sources`: production files or globs, relative to the
  repository root, for example `src/q_learning.ad?`.
  They map coverage to the module, so do not include tests.

List modules in the order a reader would explore them:
core domain first, infrastructure last. Include
production modules that have no tests at all.

## 4. Test Entries

One entry per test case, not per file.

| Field | Rule |
| --- | --- |
| `name` | The test routine's name in code. |
| `runnerName` | The exact name the runner prints, when it differs. For AUnit text output it is usually `<Suite Name> : <Routine Name>`. |
| `type` | `unit`, `integration`, `functional` or `e2e`, by what the test does, not only its folder. |
| `area` | The area folder, for example `q_learning`. |
| `modules` | Every module whose code the test exercises directly. Ids from section 3. |
| `file` | Path relative to the repository root. |
| `line` | Line where the test routine starts. |
| `covers` | One sentence: the behaviour verified. |
| `steps` | Two to five short items: setup, action, assertion, with the real values from the code. |

Type rules:

- `unit`: one module, no I/O, no clock, no randomness
  without a fixed seed.
- `integration`: two or more modules working together,
  or one module with real files, network or database.
- `functional`: a whole feature through its public entry points.
- `e2e`: the built program run as a user would run it.

Good `covers`: "Update applies the Bellman equation with
α 0.5 and γ 0.9 and expects 7.8."
Bad `covers`: "Tests the update."

## 5. Gaps

At most eight gaps, highest risk first. Each has
`priority` (`high`, `medium`, `low`), a `title` that
names the action, and a `detail` with the evidence.

Look for:

- Modules with no tests, or no tests of a given type
  where that type matters (for example no integration
  test between two modules that exchange data).
- Public subprograms with branches no test reaches:
  error paths, boundaries, empty inputs.
- Tests that depend on randomness, time or order
  without fixing them.
- Tests whose name and assertions disagree.
- Tests that exist but are not registered.
- Tests guarded by an environment variable that CI does
  not set.

Do not add gaps for failures: the workflow adds those
from the run.

## 6. Output

Write `.ai-agents/test-report.json`, UTF-8, at most 2 MB:

```json
{
  "language": "Ada 2022",
  "buildTool": "Alire",
  "framework": "AUnit",
  "testCommand": "alr build && ./bin/survplay_tests",
  "workingDirectory": "tests",
  "reports": "",
  "modules": [
    {
      "id": "Q_Learning",
      "description": "Q-table and ε-greedy policy",
      "sources": ["src/q_learning.ads", "src/q_learning.adb"]
    }
  ],
  "tests": [
    {
      "name": "Test_Update_Applies_Bellman",
      "runnerName": "Q_Learning Tests : Test_Update_Applies_Bellman",
      "type": "unit",
      "area": "q_learning",
      "modules": ["Q_Learning"],
      "file": "tests/src/unit_tests/q_learning_tests/q_learning_tests.adb",
      "line": 40,
      "covers": "Update applies Q(s,a) ← Q(s,a) + α·(r + γ·max Q(s′) − Q(s,a)).",
      "steps": [
        "α 0.5, γ 0.9, r 10, max Q(s′) 4",
        "Initial Q(s,a) 2",
        "Expects 7.8 with tolerance 1e-6"
      ]
    }
  ],
  "gaps": [
    {
      "priority": "high",
      "title": "Test Training_Metrics Export_CSV",
      "detail": "No test calls Export_CSV, which writes the file used by the training chart."
    }
  ]
}
```

Rules:

- `workingDirectory` and `reports` are relative to the
  repository root. `reports` may be a file or a folder.
- The workflow runs `testCommand` from inside
  `workingDirectory`. Do not start it with `cd`.
- Write every human-readable field in English.
- Single-line strings everywhere except `detail`.
- Every module id used in a test must exist in `modules`.
- Do not wrap the file in Markdown or add comments.
