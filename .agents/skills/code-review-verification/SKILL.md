---
name: code-review-verification
description: Review implementation diffs and verify correctness, security, regression risk and readiness before reporting completion.
---

# Code Review Verification

Read applicable AGENTS.md and inspect actual code before editing. Project requirements override illustrative implementation details.

## Workflow
1. Compare diff to requirements, inspect affected callers, migrations and failure paths.
2. Prioritize correctness, authorization, transaction boundaries, data loss and regressions.
3. Run relevant tests/lint/build and inspect outputs.
4. Fix concrete defects within scope; report remaining findings and untested parts.

## Verification
Mark complete only against evidence; no auto commit/push/deploy without permission.
