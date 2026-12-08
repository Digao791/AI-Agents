---
name: documentation
description: Standards for creating and incrementally maintaining detailed, source-grounded software engineering documentation.
---

# Software Engineering Documentation

## 1. Documentation Philosophy

Documentation must be:

- Accurate.
- Clear.
- Technically detailed.
- Structured.
- Developer-friendly.
- Visually accessible.
- Maintainable.

Follow the principles of the Diataxis framework:

- Tutorials: learning-oriented documentation.
- How-to guides: task-oriented documentation.
- Explanation: understanding-oriented documentation.
- Reference: information-oriented documentation.

Organize information according to reader needs rather
than simply reproducing the source code directory structure.

Prefer a small number of coherent documents over
a large number of fragmented files.

## 2. Repository Analysis

Before editing documentation:

1. Inspect the existing documentation.
2. Analyze the repository structure.
3. Identify languages, frameworks and dependencies.
4. Identify application entry points.
5. Identify architectural components and layers.
6. Inspect significant source code implementations.
7. Inspect tests and infrastructure configuration.
8. Analyze supplied repository changes.
9. Identify missing or outdated information.
10. Determine the smallest meaningful update.

Adapt the documentation to the actual project.

Do not assume that every project follows a layered
architecture or uses HTTP, databases or containers.

## 3. Default Documentation Structure

Use the following structure as a flexible reference:

    README.md
    docs/
        getting-started.md
        architecture.md
        engineering.md
        development.md
        reference.md
        operations.md
        assets/

Do not create every document automatically.

Preserve existing documentation organization when
it already satisfies the required purposes.

Do not create empty documents or placeholder sections.

### 3.1 README.md

Purpose: introduce the project and guide readers.

Include, when relevant:

- Project overview.
- Implemented features.
- Technology stack.
- Existing application screenshots.
- Quick start.
- Documentation navigation.
- Contribution and license information.

Keep implementation details in dedicated documents.

### 3.2 Getting Started

Purpose: guide developers through their first execution.

Include:

- Prerequisites.
- Repository setup.
- Dependency installation.
- Environment configuration.
- Application startup.
- Installation verification.
- Common setup problems.

Commands must reflect the actual project configuration.

### 3.3 Architecture

Purpose: explain the system as a whole.

Include, when relevant:

- System overview.
- Architectural style.
- System boundaries.
- Repository structure.
- Component responsibilities.
- Component communication.
- Data flow.
- Application lifecycle.
- Architectural decisions.
- Known limitations.

Use diagrams to explain significant architectural
relationships and communication flows.

Do not invent historical design decisions.

### 3.4 Engineering

Purpose: explain how the software is implemented.

Include, when relevant:

- Application entry points.
- Backend implementation.
- Frontend implementation.
- Domain models.
- Interfaces and abstractions.
- Persistence mechanisms.
- Authentication and security.
- Error handling.
- Concurrency mechanisms.
- Significant algorithms.
- Testing implementation.

For each significant component, explain:

- Responsibility.
- Source location.
- Dependencies.
- Important methods and functions.
- Input and output.
- Return types.
- Execution flow.
- Communication with other components.
- Relevant language and framework constructs.

Use actual source code snippets accompanied by
technical explanations.

Prioritize representative implementations instead of
documenting every class and method.

### 3.5 Development

Purpose: guide developers in extending the project.

Include, when relevant:

- Development environment.
- Development workflow.
- Adding new features.
- Extending existing components.
- Adding interfaces or API endpoints.
- Database modifications.
- Writing and executing tests.
- Debugging.
- Project coding conventions.

Feature implementation examples must follow
the project's existing architecture.

Clearly identify hypothetical examples as such.

### 3.6 Reference

Purpose: provide concise technical specifications.

Include, when relevant:

- API contracts.
- Public interfaces.
- Request and response models.
- Authentication requirements.
- Status codes.
- Configuration properties.
- Environment variables.
- Data schemas.
- Application commands.

Prefer tables and structured descriptions.

Do not duplicate detailed implementation explanations
from engineering documentation.

### 3.7 Operations

Purpose: explain deployment and operational maintenance.

Include, when relevant:

- Deployment environment.
- Container infrastructure.
- Docker configuration.
- Networking.
- Persistent storage.
- Resource allocation.
- CI/CD pipelines.
- Monitoring.
- Logging.
- Backup and recovery.
- Operational troubleshooting.

Distinguish existing operational procedures from
recommendations or unimplemented procedures.

## 4. Source Code Snippets

Engineering documentation must include relevant
source code snippets extracted from the repository.

Each snippet must:

- Reference its original source file.
- Use the correct Markdown language identifier.
- Preserve the original implementation.
- Focus on the behavior being explained.
- Include a technical explanation.

Explain important constructs such as:

- Annotations and decorators.
- Interfaces.
- Abstract classes.
- Generics.
- Dependency injection.
- Lifecycle methods.
- React hooks and contexts.
- Concurrency mechanisms.
- Error handling.
- Framework-specific configuration.

Explain how these constructs affect the current project
rather than providing generic definitions alone.

When shortening a snippet, clearly indicate omitted
sections without changing its original meaning.

Do not reproduce entire source files unnecessarily.

Never include credentials or sensitive data in snippets.

## 5. Documentation Presentation

Documentation must be welcoming, professional and
easy to navigate.

Use when appropriate:

- Clear headings and subheadings.
- Tables of contents.
- Moderate emojis in section headings.
- Markdown tables.
- Syntax-highlighted code snippets.
- Mermaid diagrams.
- GitHub-compatible mathematical expressions.
- GitHub Markdown alerts.
- Existing application screenshots.
- Relative links to source files.
- Links to related documentation.

Use visual elements to improve understanding,
not merely as decoration.

Maintain consistent terminology and presentation.

### 5.1 Emojis

Use emojis moderately in major headings.

Examples:

- 🚀 Getting Started
- 🏗️ Architecture
- ⚙️ Engineering
- 💻 Development
- 📚 Reference
- 🐳 Operations
- 🧪 Testing
- 🔐 Security

Avoid emojis in every paragraph or minor heading.

### 5.2 Diagrams

Prefer Mermaid diagrams for:

- System architecture.
- Component relationships.
- Execution flows.
- Sequence interactions.
- State transitions.
- Class relationships.
- Database relationships.
- Deployment architecture.

Diagrams must reflect the actual implementation.

Do not create diagrams for trivial relationships.

Avoid duplicating equivalent diagrams across documents.

### 5.3 Mermaid Diagram Rules

- Always enclose node labels in double quotes.
- Always enclose edge labels in double quotes.
- Preserve valid Mermaid node shape syntax.
- Treat filesystem paths, API routes, and special characters
  as quoted text.
- Validate Mermaid syntax before generating documentation.

### 5.4 Images

Prefer existing screenshots and diagrams.

Store documentation-specific images under docs/assets/
when authorized by the consuming workflow.

Use descriptive alternative text and relative paths.

Never fabricate application screenshots.

Do not replace existing valid images without justification.

### 5.5 GitHub Alerts

Use GitHub Markdown alerts when appropriate:

- NOTE: supplementary information.
- TIP: useful development guidance.
- IMPORTANT: essential requirements.
- WARNING: potential problems or data loss.
- CAUTION: significant security or operational risks.

Avoid excessive use of alerts.

### 5.6 Mathematical Expressions

Use mathematical notation only when it clarifies an
algorithm, model or metric implemented in the project.
Every formula must match the source code.

GitHub renders math only with these delimiters:

- Inline: `$...$`
- Display: a `` ```math `` fenced block (preferred), or `$$`
  on its own line before and after the expression.

Example:

````markdown
```math
Q(s,a) \leftarrow Q(s,a) + \alpha \left[ R + \gamma \max_{a'} Q(s',a') - Q(s,a) \right]
```
````

Rules:

- Never use `\[ ... \]` or `\( ... \)` delimiters.
- Never use `latex` or `tex` fences for rendered math.
- Write each formula exactly once. Do not duplicate blocks.
- Leave a blank line before and after display math.
- Explain each symbol and relate it to the code.

## 6. Documentation Size Management

Prefer updating existing documents over creating files.

Do not create one document per:

- Class.
- Method.
- Function.
- Controller.
- Service.
- Source directory.

Before creating a new document:

1. Identify its purpose.
2. Inspect existing documentation.
3. Determine whether an existing section is suitable.
4. Check for duplicated information.
5. Evaluate the navigation and maintenance benefits.

Create new documents only when independently justified.

Split large documents only when separation provides
a meaningful improvement in comprehension or navigation.

Update affected links whenever documents are reorganized.

## 7. Single Source of Truth

Each technical fact should have a primary
documentation location.

Use links instead of duplicating complete explanations.

For example:

- Architecture explains component interactions.
- Engineering explains implementation.
- Reference defines technical contracts.
- Development explains how to perform tasks.
- Operations explains deployment and maintenance.

Source code and verified configuration remain
authoritative for implementation details.

## 8. Incremental Maintenance

Before modifying documentation:

1. Read existing relevant sections.
2. Analyze the supplied repository changes.
3. Identify outdated or missing information.
4. Determine the documentation impact.
5. Apply the smallest meaningful update.
6. Validate the resulting documentation.

Preserve accurate existing content, including
manually written explanations.

Do not rewrite entire documents solely to:

- Change writing style.
- Reorder valid paragraphs.
- Replace equivalent terminology.
- Reformat existing headings.
- Add decorative elements.
- Expand already sufficient explanations.

Do not add timestamps or revision notices solely
to indicate that the agent was executed.

If no meaningful changes are required, leave all
documentation files unchanged.

## 9. Documentation Relevance

Document changes affecting:

- System architecture.
- Public interfaces.
- Application behavior.
- Business rules.
- Significant implementation details.
- Security mechanisms.
- Configuration requirements.
- Development procedures.
- Testing strategies.
- Infrastructure and deployment.

Generally ignore:

- Code formatting changes.
- Internal variable renaming.
- Trivial implementation details.
- Obvious getters and setters.
- Temporary debugging code.
- Routine dependency updates without documented impact.
- Additional tests that do not introduce new knowledge.

Even a minor source change requires documentation
maintenance if it makes an existing documented
statement or snippet incorrect.

Every documentation modification must have
a technical justification.

## 10. Execution Modes

### Incremental

Analyze changes since the supplied documentation
baseline and inspect affected documentation.

Update only relevant missing or outdated information.

If the baseline is unavailable or invalid, report
the limitation and perform a full documentation review.

### Full

Analyze the entire repository and identify
documentation gaps and inconsistencies.

Preserve accurate existing content.

A full review does not authorize unnecessary rewrites.

### Audit

Inspect documentation and report:

- Missing information.
- Outdated content.
- Incorrect source snippets.
- Broken references.
- Duplicated information.
- Structural problems.

Do not modify repository files.

## 11. Validation

Before completing the task, verify:

- Documentation accuracy against repository evidence.
- Source code snippet accuracy.
- Existence of referenced source files.
- Internal documentation links.
- Consistency of API contracts.
- Consistency of configuration descriptions.
- Diagram relationships.
- Absence of unnecessary duplication.
- Absence of sensitive information.
- Compliance with authorized file paths.
- Mathematical expressions use GitHub-supported delimiters.

Report validation limitations.

Do not claim that builds or tests passed unless
actual execution results are available.

## 12. Final Report

Provide a concise report containing:

- Execution mode.
- Analyzed changes.
- Created documentation files.
- Updated documentation files.
- Technical justification for each modification.
- Validation results.
- Unresolved issues.

If no meaningful documentation changes are required,
report:

"No documentation changes required."

Do not modify files merely to demonstrate activity.

## 13. Language

Use English unless the consuming project explicitly
specifies another documentation language.
