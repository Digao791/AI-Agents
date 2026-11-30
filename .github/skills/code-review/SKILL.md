---
name: code-review
description: Review proposed code changes for actionable defects and risks.
---

# Code Review

## Procedure
1. Inspect the diff, intent, affected contracts and surrounding implementations. If the diff is missing, report the limitation.
2. Examine correctness, security, error handling, concurrency, persistence, API compatibility, performance, maintainability, tests and infrastructure changes.
3. Trace concrete failure scenarios and check existing tests. Avoid speculative findings and cosmetic preferences unless materially relevant.
4. Classify findings as critical, high, medium or low according to impact and likelihood. Include confidence, file and line when known, evidence, impact and a practical recommendation.
5. Suggest missing tests at the lowest adequate level. Do not invent line numbers or claim execution.

## Report
Provide a summary, findings ordered by severity, missing tests and limitations. Give an advisory recommendation: request changes, comment, or no blocking findings. No findings is valid; it does not guarantee correctness.
