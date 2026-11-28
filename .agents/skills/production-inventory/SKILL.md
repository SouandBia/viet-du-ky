---
name: production-inventory
description: Implement crafting, ingredients, equipment, quality, batch jobs and inventory in Việt Du Ký.
---

# Production Inventory

Read applicable AGENTS.md and inspect actual code before editing. Project requirements override illustrative implementation details.

## Workflow
1. Check recipe unlock, equipment, quantities and shop/player ownership.
2. Version recipe and quality rules; bound quality, use server time and deterministic inputs for repeatable outcomes.
3. Reserve or consume stock and create production job atomically; finish and claim once.
4. Model inventory movements with units; separate inventory cost from revenue and do not allow negative stock.

## Verification
Test insufficient stock, missing recipe, concurrent production/sales, retry, early claim, quality boundary and inventory reconciliation.
