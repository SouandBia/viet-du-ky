---
name: economy-balancing
description: Model game market, pricing, profit, inflation, progression fairness and simulation ticks in Việt Du Ký.
---

# Economy Balancing

Read applicable AGENTS.md and inspect actual code before editing. Project requirements override illustrative implementation details.

## Workflow
1. Read spec III–V and IX. Track sources/sinks and distinguish xu from real revenue.
2. Calculate revenue, COGS, gross/net profit and conversion with explicit units/window and no double counting.
3. Bound parameter changes and use versioned config, seeded simulations, tick idempotency and replay.
4. Compare new/free/high-performing/marketing-heavy stores without giving spend a guaranteed advantage.
5. Allow losses and recovery; avoid artificially guaranteed daily profit.

## Verification
Run sensitivity and multi-seed simulations, check conservation and no negative balances, monitor source/sink ratio, market concentration and conversion. Document assumptions; not production balance guarantees.
