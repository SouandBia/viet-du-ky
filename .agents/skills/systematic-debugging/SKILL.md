---
name: systematic-debugging
description: Diagnose reproducible software failures and regressions before changing code.
---

# Systematic Debugging

Read applicable AGENTS.md and inspect actual code before editing. Project requirements override illustrative implementation details.

## Workflow
1. Reproduce failure; gather logs, exact inputs, expected vs actual behavior and environment.
2. Trace boundary by boundary and form a falsifiable root-cause hypothesis.
3. Change the smallest responsible code path, not symptoms; do not weaken validation to pass tests.
4. Add regression test and rerun affected and nearby tests.

## Verification
Report evidence of root cause, change, test commands/results and unresolved blockers.
