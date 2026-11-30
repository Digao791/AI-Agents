---
name: security-analysis
description: Identify evidence-based software security risks through defensive analysis.
---

# Security Analysis

## Procedure
1. Map entry points, protected resources, trust boundaries and attacker-controlled inputs.
2. Examine authentication, authorization, session handling, input validation, injection, data protection, filesystem traversal, network configuration, containers, dependencies and CI/CD permissions.
3. Trace evidence to affected code and configuration. Consider deployment assumptions and existing mitigations. A read-only Docker socket mount alone is not an authorization boundary.
4. Report secrets only by location and type; never reproduce their values. Report dependency CVEs only with verified evidence supplied or obtained through authorized sources.
5. Classify severity and confidence, distinguish confirmed from potential findings, and describe prerequisites, impact and defensive remediation. Avoid active exploitation and production probing.
6. Recommend regression tests and safer configurations. Keep sensitive findings in an appropriately restricted report.

## Report
Provide threat-model summary, prioritized findings with locations, evidence (redacted), impact, mitigations, recommended tests and limitations. State whether analysis was static only. No findings does not establish security.
