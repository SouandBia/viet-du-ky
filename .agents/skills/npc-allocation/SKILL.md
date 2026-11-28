---
name: npc-allocation
description: Design or test NPC customer allocation: uniform random, business performance, trends and marketing; not purchase decisions.
---

# Npc Allocation

Read applicable AGENTS.md and inspect actual code before editing. Project requirements override illustrative implementation details.

## Workflow
1. Read spec IV and V.6. Define eligible stores by need/region/open status; record candidate sets.
2. Use independent seeded random draws for uniform branch, equal probability per eligible store, no payer/revenue advantage.
3. Implement revenue via rolling normalized score with caps, trend via bounded demand and marketing via capped diminishing returns.
4. Use versioned weights and reallocation rules; conserve NPC count and preserve uniform share.
5. Allocation emits visits/opportunities only; never credits revenue or forces purchase.

## Verification
Test uniform distribution across seeds, cold starts, empty candidates, weight sum, cap, seed replay, no duplicate visit, marketing does not imply sale. See references/allocation-policy.md.
