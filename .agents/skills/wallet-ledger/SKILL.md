---
name: wallet-ledger
description: Implement and audit integer-xu wallet, ledger, money sources/sinks and atomic debits in Việt Du Ký.
---

# Wallet Ledger

Read applicable AGENTS.md and inspect actual code before editing. Project requirements override illustrative implementation details.

## Workflow
1. Use one visible xu balance; store immutable transaction history with source, reference, idempotency key and timestamps.
2. Validate positive amounts, authorization and balance in the database transaction; update ledger and business state atomically.
3. Prevent concurrent overdraft, duplicate rewards and client-side balance mutation. Reconcile balance from ledger.
4. No cash-out, direct player transfers or real goods purchases. Real payment disabled by default.

## Verification
Test duplicate requests, competing debits, failed rollback, signed amount/overflow boundaries, source attribution and reconciliation.
