"""Model of the paths in polarsource/polar#15309 (duplicate cycle order at trial end when a
next-period product change is combined with the trial ending) and #15341 (a failed card
payment leaves a DiscountRedemption row that blocks retry). Not Polar code."""
import random


def trial_end_cycle(sub, mode):
    """Two code paths fire at trial end: the trial-end cycle and the pending product change.
    as_reported: each creates a cycle order. guarded: one order per (subscription, period_start)."""
    orders = []
    def create(reason):
        k = (sub["id"], sub["period_start"])
        if mode == "guarded" and any((o["sub"], o["period_start"]) == k for o in orders):
            return
        orders.append({"sub": sub["id"], "period_start": sub["period_start"], "reason": reason, "amount": sub["price"]})
    create("trial_end")
    if sub.get("pending_change"):
        create("product_change_next_period")
    return orders


def checkout(discount, customer, card_ok, mode, redemptions, orders):
    """as_reported: redemption row created at confirm(), before the payment result; cleanup misses this path.
    guarded: redemption is written in the same unit as the paid order (or released on failure)."""
    used = sum(1 for r in redemptions if r == (discount["id"], customer))
    if used >= discount["max_per_customer"]:
        return "DiscountRedemptionLimitReached"
    if mode == "as_reported":
        redemptions.append((discount["id"], customer))
        if not card_ok:
            return "card_declined"
        orders.append({"customer": customer, "discount": discount["id"]}); return "paid"
    if not card_ok:
        return "card_declined"
    redemptions.append((discount["id"], customer)); orders.append({"customer": customer, "discount": discount["id"]}); return "paid"
