---
name: market-trend
description: Implement weather, seasons, external trends, demand and bounded market updates in Việt Du Ký.
---

# Market Trend

Read applicable AGENTS.md and inspect actual code before editing. Project requirements override illustrative implementation details.

## Workflow
1. Use mock provider by default; define adapter schema, provenance, time, freshness, timeout, cache and fallback.
2. Only licensed/authorized sources; no unapproved scraping or API spending.
3. AI may propose structured signals; validate, clamp and apply server-side. Do not let AI directly alter wallet or prices.
4. Use idempotent scheduled ticks, locks, bounded catch-up and observability.

## Verification
Test stale/malformed/failed feeds, rate limit, duplicate tick, maximum effect and reproducible fallback. No live external call in CI.
