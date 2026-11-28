---
name: frontend-testing-debugging
description: Test React, MapLibre and Phaser UI behavior with browser automation and diagnose frontend failures.
---

# Frontend Testing Debugging

Read applicable AGENTS.md and inspect actual code before editing. Project requirements override illustrative implementation details.

## Workflow
1. Use available trusted browser tooling or local Playwright with test server.
2. Exercise user flows and inspect console/network failures, state persistence and loading/error UI.
3. Check game canvas, input/collision, navigation and responsive behavior.
4. Use fixture accounts and data; never transmit secrets to external tools.

## Verification
Run typecheck/build and relevant E2E, capture evidence where useful; if browser unavailable state blocker rather than invent results.
