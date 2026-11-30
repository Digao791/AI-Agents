---
name: pull-request
description: Prepare pull request metadata from actual changes and verification evidence.
---

# Pull Request

## Procedure
1. Read the actual diff and supplied reports. Identify intent, affected components and user-visible impact.
2. If no changes exist, recommend no pull request. If verification failed or is missing, explicitly report that fact; publication is the workflow's decision.
3. Use the repository PR template if supplied. Prefer Conventional Commits: `type(scope): description` (scope optional). Types include feat, fix, test, docs, refactor, perf, build, ci and chore.
4. Write a body covering Summary, Changes, Verification, and Risks and Limitations. Include test counts only when supported by results; distinguish skipped, failed and not executed.
5. For generated tests, describe covered scenarios and levels. For documentation, describe corrected or added information. Avoid secrets and unsupported claims.

## Output
Return a JSON object with `shouldCreatePullRequest` (boolean). If true, include `title`, `body`, `commitMessage`, and `labels` (suggestions only). If false, include `reason`. Use a different format only when explicitly requested by the workflow. No Markdown fences around JSON.
