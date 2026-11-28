---
name: payment-compliance
description: Design mock/sandbox top-ups, wallet settlement, webhook security and pre-launch compliance gates.
---

# Payment Compliance

Read applicable AGENTS.md and inspect actual code before editing. Project requirements override illustrative implementation details.

## Workflow
1. Read spec III, X, XIV and XV.8. Real-money payments are disabled by default; do not make live transactions.
2. Use provider adapter and server-defined product/price; verify webhook signature, event identity, amount/currency and replay.
3. Credit xu once after confirmed server-side event in atomic ledger transaction; reconcile and model failure/refund policy explicitly.
4. No cash-out, P2P transfer or purchase of real goods. Keep payment/brand/age/map/legal launch gates blocked until qualified review.

## Verification
Test invalid signature, duplicate/out-of-order webhook, incorrect amount/currency, client forgery and reconciliation; only mock/sandbox data. Document unresolved regulatory questions.
