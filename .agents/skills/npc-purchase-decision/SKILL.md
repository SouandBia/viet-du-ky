---
name: npc-purchase-decision
description: Design or debug independent NPC purchase decisions, conversion, rejection reasons and sale settlement in Việt Du Ký.
---

# Npc Purchase Decision

Read applicable AGENTS.md and inspect actual code before editing. Project requirements override illustrative implementation details.

## Workflow
1. Read spec V. Consume visits from any allocation strategy through one engine.
2. Reject incompatible need, unaffordable total price, insufficient stock, unavailable service/capacity or excessive wait.
3. Score relative price/WTP, quality, trust and service; bounded probability, injected seeded RNG, versioned config.
4. Emit decision plus reason; transaction service rechecks stock/capacity, settles sale and ledger once.
5. Track potential, visits, completed purchases and repeat behavior separately. Never call LLM per NPC.

## Verification
Test overpriced/low-quality, budget boundary, no stock, long wait, monotonic price effect all else equal, concurrent last-item sale and retry. See references/purchase-policy.md.
