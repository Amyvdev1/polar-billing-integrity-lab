# Subscription-cycle and discount-redemption integrity lab for Polar

Independent engineering lab by Amy Villa. **Not affiliated with or endorsed by Polar.** It cites public issues and status updates by link; the reporters and maintainers did that work, and this repository does not claim to have discovered any of it. The goal is the fix side: reconciliation, safe repair and regression tests.

> **This is a model, not Polar's product.** The code here re-creates the failure path *as it is described in the public sources below*, plus a read-only reconciler and a guarded alternative. Nothing in this repository was run against Polar's code, service, API or infrastructure. Numbers below are measurements of this model, not of Polar.

## The problem (public sources, checked 27 Nov 2026)

| What the source describes | Source | Date (UTC) | Status on 27 Nov 2026 |
|---|---|---|---|
| #15309 Duplicate cycle order at trial end when a next-period product change is combined with trial end (from a support ticket) | [link](https://github.com/polarsource/polar/issues/15309) | 2026-10-08 | CLOSED (completed 2026-10-13) |
| #15341 A failed card payment can leave an orphaned discount redemption that blocks retry | [link](https://github.com/polarsource/polar/issues/15341) | 2026-10-09 | OPEN |
| #16166 Checkout: don't block success on seller webhook delivery | [link](https://github.com/polarsource/polar/issues/16166) | 2026-10-30 | CLOSED (not planned) |
| Birk on X: Polar can be fully created, configured, integrated and managed with agents end-to-end | [link](https://x.com/birk/status/2121235917692174732) | 2026-11-13 | Published |

Billing state can double up or get stuck. A trial end combined with a product change double-charged a real customer (#15309, fixed in five days). A declined card leaves a discount redemption that blocks the buyer's retry (#15341, open). Billing is now also being handed to agents end to end.

## What this lab models
Models the two trial-end code paths for #15309 (as reported vs. one order per (subscription, period_start)) and the redemption-before-payment order for #15341, a read-only reconciler for duplicate cycle orders and orphaned redemptions, and agent billing-change approval tests on the shared approval module.

Approach, in three parts (the same pattern as the [Inngest Run Integrity Auditor](https://github.com/Amyvdev1/inngest-run-integrity-audit)):
1. **Reproduce** the described failure deterministically (seeded, no network beyond 127.0.0.1).
2. **Reconcile** read-only: compare what was accepted or promised with what actually happened, and sort every item into named buckets.
3. **Repair safely** where it applies: a deduplicated plan pinned to a SHA-256 digest, approved by someone other than the proposer, with an expiry, and idempotent when applied again.

## Run it
Requirements: Python 3.10 or newer. Standard library only; nothing to install. No credentials, accounts or containers.

```bash
python3 -m unittest -v && python3 run_lab.py
```
Outputs land in `results/` (`test-output.txt`, `run-output.txt`, `measurements.json`). The committed copies are from the run on 27 Nov 2026.

## Measured results (this model, 27 Nov 2026)
- 11/11 tests pass (2 negative: plain trial end not flagged, paid redemption not orphaned; 2 agent-approval negatives: an agent can't widen an approved change or approve its own; plus 5 approval negative tests).
- 1,000 trial ends with 6% carrying a next-period change: 53 duplicate cycle orders ($1,060.00 overcharged at $20) as reported; 0 with the key.
- 500 discounted checkouts with an assumed 10% first-attempt decline rate: 46 buyers blocked from retrying and 46 orphaned redemptions as reported; 0 and 0 guarded.

## Tests, including negative tests
11 tests in total. Negative tests (things that must **not** be flagged, or must be refused):
- `test_approval.py`: test_self_approval_refused
- `test_approval.py`: test_tampered_plan_refused
- `test_approval.py`: test_expired_approval_refused
- `test_approval.py`: test_reapply_is_noop
- `test_lab.py`: test_negative_plain_trial_end_not_flagged
- `test_lab.py`: test_negative_paid_redemption_not_orphaned

## NOT TESTED
- Not run against polar's server code, its Postgres schema or Stripe.
- #15309 is already fixed upstream; the lab demonstrates the reconciler as a regression net, not a live bug.
- Not run against Polar's product, staging or production in any form.

## Related work
- [Inngest Run Integrity Auditor](https://github.com/Amyvdev1/inngest-run-integrity-audit): the same reconcile-and-safe-replay pattern, measured against a real self-hosted Inngest server ([case study](https://amy-villa-signal-gallery.vercel.app/projects/inngest-run-integrity-audit)).

## License
MIT. See `LICENSE`.
