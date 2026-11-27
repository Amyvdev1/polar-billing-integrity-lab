import unittest
from model import trial_end_cycle, checkout
from reconcile import duplicate_cycle_orders, orphaned_redemptions
from approval import build_plan, approve, apply, AppliedStore, ApprovalError


class Polar15309(unittest.TestCase):
    def test_duplicate_found_and_guard_prevents(self):
        s = {"id": "s1", "period_start": "2026-12-01", "price": 2000, "pending_change": True}
        self.assertEqual(duplicate_cycle_orders(trial_end_cycle(s, "as_reported")), [("s1", "2026-12-01")])
        self.assertEqual(duplicate_cycle_orders(trial_end_cycle(s, "guarded")), [])

    def test_negative_plain_trial_end_not_flagged(self):
        s = {"id": "s2", "period_start": "2026-12-01", "price": 2000}
        self.assertEqual(duplicate_cycle_orders(trial_end_cycle(s, "as_reported")), [])


class Polar15341(unittest.TestCase):
    def test_decline_blocks_retry_as_reported(self):
        red, paid, d = [], [], {"id": "D", "max_per_customer": 1}
        checkout(d, "c", False, "as_reported", red, paid)
        self.assertEqual(checkout(d, "c", True, "as_reported", red, paid), "DiscountRedemptionLimitReached")
        self.assertEqual(orphaned_redemptions(red, paid), [("D", "c")])

    def test_negative_paid_redemption_not_orphaned(self):
        red, paid, d = [], [], {"id": "D", "max_per_customer": 1}
        checkout(d, "c", True, "guarded", red, paid)
        self.assertEqual(orphaned_redemptions(red, paid), [])


class AgentBillingChange(unittest.TestCase):
    """Agent-initiated billing change: the human approves the exact change set, nothing else."""
    def test_agent_cannot_widen_an_approved_change(self):
        plan = build_plan([{"key": "sub_1:price", "to": 2900}], "agent:billing-automation", "polar-billing-change", now=0)
        ap = approve(plan, "merchant@owner", now=0)
        plan["body"]["items"].append({"key": "sub_2:price", "to": 0})
        with self.assertRaises(ApprovalError):
            apply(plan, ap, lambda it: None, AppliedStore(), now=1)

    def test_agent_cannot_approve_its_own_change(self):
        plan = build_plan([{"key": "sub_1:cancel"}], "agent:billing-automation", "polar-billing-change", now=0)
        with self.assertRaises(ApprovalError):
            approve(plan, "agent:billing-automation", now=0)


if __name__ == "__main__":
    unittest.main()
