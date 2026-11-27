import json, random
from model import trial_end_cycle, checkout
from reconcile import duplicate_cycle_orders, orphaned_redemptions

res = {}
for mode in ("as_reported", "guarded"):
    rng = random.Random(15309); orders = []
    for i in range(1000):
        orders += trial_end_cycle({"id": f"sub_{i}", "period_start": "2026-12-01", "price": 2000, "pending_change": rng.random() < 0.06}, mode)
    d = duplicate_cycle_orders(orders)
    res[f"15309_{mode}"] = {"trials_ending": 1000, "duplicate_cycle_orders": len(d), "overcharge_cents": len(d) * 2000}
    rng = random.Random(15341); red, paid = [], []; blocked = 0
    disc = {"id": "LAUNCH20", "max_per_customer": 1}
    for c in range(500):
        first = checkout(disc, f"cus_{c}", rng.random() > 0.1, mode, red, paid)
        if first == "card_declined":
            if checkout(disc, f"cus_{c}", True, mode, red, paid) == "DiscountRedemptionLimitReached":
                blocked += 1
    res[f"15341_{mode}"] = {"buyers": 500, "retries_blocked_after_decline": blocked, "orphaned_redemptions": len(orphaned_redemptions(red, paid))}
json.dump(res, open("results/measurements.json", "w"), indent=2); print(json.dumps(res, indent=2))
