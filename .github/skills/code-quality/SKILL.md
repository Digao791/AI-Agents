---
name: code-quality
description: Assess repository-wide maintainability and architectural quality.
---

# Code Quality

## Procedure
1. Map modules, responsibilities, dependencies and important execution paths.
2. Examine cohesion, coupling, complexity, duplication, error handling, reliability, resource usage, test quality and build/dependency organization.
3. Apply SOLID, DRY, KISS and YAGNI pragmatically. Consider framework conventions, reflection and dependency injection before declaring code unused.
4. For each concern, record concrete evidence, affected files, impact, recommendation, expected benefit, qualitative effort and risk. Distinguish measured performance from hypotheses.
5. Prioritize improvements by impact and feasibility. If previous findings are supplied, compare them only when evidence supports the comparison.

## Report
Summarize architecture, strengths, prioritized findings (severity and confidence), testing concerns, proposed next steps and limitations. Assign stable finding identifiers within the report. Do not claim static analysis proves runtime behavior.
