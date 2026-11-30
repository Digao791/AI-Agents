---
name: refactoring
description: Implement explicitly authorized behavior-preserving refactoring.
---

# Refactoring

## Procedure
1. Read the authorized request or quality finding and verify its evidence. Identify affected callers, contracts and existing coverage.
2. Propose the smallest behavior-preserving change. If authorization or scope is unclear, stop and report the blocker.
3. Prefer local extraction, clearer internal names, removal of proven duplication and simplification of control flow. Avoid speculative redesign.
4. Treat authentication, persistence, transactions, concurrency and cross-module changes as high risk. Require explicit authorization and adequate verification evidence before proceeding.
5. Preserve error behavior, side effects, ordering and public interfaces. Do not weaken tests or silently introduce features.
6. Review the diff against the authorized scope. Recommend verification commands and missing tests; execution belongs to the workflow unless explicitly authorized.

## Report
State implemented, deferred, rejected or no changes. List affected files, rationale, behavior-preservation assumptions, risk, required verification and limitations. Do not claim equivalence or passing tests without evidence.
