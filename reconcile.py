"""Read-only reconciler for subscription cycles and discount redemptions."""
from collections import Counter


def duplicate_cycle_orders(orders):
    c = Counter((o["sub"], o["period_start"]) for o in orders)
    return sorted(k for k, v in c.items() if v > 1)


def orphaned_redemptions(redemptions, orders):
    red, paid = Counter(redemptions), Counter((o["discount"], o["customer"]) for o in orders)
    return sorted(k for k in red if red[k] > paid.get(k, 0))
