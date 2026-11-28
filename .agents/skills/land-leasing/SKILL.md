---
name: land-leasing
description: Implement starter plots, leases, renewals, expiry and protected-land eligibility in Việt Du Ký.
---

# Land Leasing

Read applicable AGENTS.md and inspect actual code before editing. Project requirements override illustrative implementation details.

## Workflow
1. Read spec II.3–4. Check land classification and player ownership/limits server-side.
2. Grant exactly one free starter plot atomically and idempotently.
3. Lease and debit xu in one transaction with DB constraints/locking; use server clock, explicit period and history.
4. On expiry preserve movable assets in storage; prevent unauthorized usage and avoid duplicate renewals. No sale, permanent purchase or P2P transfer.

## Verification
Test concurrent leases, retries, zero balance, expiry/renewal races, protected or unknown plots, ownership and asset preservation.
