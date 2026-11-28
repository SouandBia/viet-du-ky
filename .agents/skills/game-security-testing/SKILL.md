---
name: game-security-testing
description: Threat-model and test authorization, game economy abuse, uploads, background jobs and dependency safety.
---

# Game Security Testing

Read applicable AGENTS.md and inspect actual code before editing. Project requirements override illustrative implementation details.

## Workflow
1. Review root AGENTS.md and affected trust boundaries. Enumerate client, API, DB, worker, asset and third-party entry points.
2. Check ownership/RBAC, IDOR, injection, rate limiting, token expiry, SSRF, upload validation, secret leakage and replay.
3. Use negative cases for duplicate quests, leases, sales and wallet manipulation; verify database-level invariants.
4. Audit dependencies and external skill files before execution; keep test scope local and authorized.

## Verification
Record findings with reproduction, severity, affected path, fix and regression test. Never attack external services or claim unrun scans passed.
