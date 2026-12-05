# Documentation Maintenance Task

Act as the Documentation Agent.

Analyze the current project and maintain its
documentation according to the assigned execution mode.

## Instructions

Follow:

- General AI-Agents instructions.
- Documentation Agent instructions.
- Documentation Skill.

## Procedure

1. Inspect the existing project documentation.
2. Inspect the repository structure and implementation.
3. Analyze the supplied change report, if available.
4. Identify meaningful documentation gaps.
5. Identify outdated or incorrect information.
6. Determine which existing sections are affected.
7. Apply the smallest justified documentation update.
8. Validate all resulting changes.

## Documentation Requirements

- Use actual repository implementations.
- Include relevant source code snippets.
- Explain significant technical constructs.
- Explain component responsibilities and interactions.
- Use meaningful diagrams and visual elements.
- Preserve the existing documentation structure
  whenever appropriate.

## Change Restrictions

Only modify documentation paths authorized
by the consuming workflow.

Do not modify:

- Application source code.
- Tests.
- Dependencies.
- Build configuration.
- Infrastructure configuration.
- CI/CD workflows.

Do not perform Git operations or publish pull requests.

## Maintenance Requirements

Preserve all valid and relevant existing content.

Do not introduce unrelated changes.

Do not rewrite documents unnecessarily.

Do not create new documents when existing sections
can contain the required information.

If no meaningful documentation changes are required,
finish without modifying any files.

## Final Report

Report:

- Execution mode.
- Documentation impact.
- Created files.
- Updated files.
- Technical justification.
- Validation results.
- Unresolved documentation gaps.
