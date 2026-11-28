---
name: test-driven-development
description: Write focused tests for new behavior or bug fixes, then implement and refactor safely.
---

# Test Driven Development

Read applicable AGENTS.md and inspect actual code before editing. Project requirements override illustrative implementation details.

## Workflow
1. Choose observable acceptance behavior and test level.
2. For bugs, reproduce the failure before changing code where practical.
3. Implement minimal fix, run tests, refactor without altering semantics.
4. Cover boundaries, error paths and concurrent/idempotent operations when relevant.

## Verification
Report actual red/green outcomes; do not claim test results that were not observed.
