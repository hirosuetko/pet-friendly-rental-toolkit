"""Unit tests for the Quota Governor reference implementation."""

import unittest

from quota_governor import (
    Cycle,
    CycleState,
    HandoffPackage,
    IdempotencyLedger,
    Level,
    SessionGuard,
    Unit,
    WriterLock,
    classify,
    idempotency_key,
)


class TestClassify(unittest.TestCase):
    def test_thresholds(self):
        self.assertIs(classify(10), Level.G0)
        self.assertIs(classify(50), Level.G1)
        self.assertIs(classify(70), Level.G2)
        self.assertIs(classify(85), Level.G3)
        self.assertIs(classify(95), Level.G4)

    def test_projection_forces_g4(self):
        # Below 95% but projected to run out within 12 hours.
        self.assertIs(classify(80, hours_to_exhaustion=6), Level.G4)
        self.assertIs(classify(80, hours_to_exhaustion=30), Level.G2)


class TestSessionGuard(unittest.TestCase):
    def test_shed_triggers(self):
        self.assertFalse(SessionGuard().should_shed())
        self.assertTrue(SessionGuard(turns=40).should_shed())
        self.assertTrue(SessionGuard(summarizations=2).should_shed())
        self.assertTrue(SessionGuard(cost_pct=3.0).should_shed())
        self.assertTrue(SessionGuard(bytes_read=2 * 1024 * 1024).should_shed())

    def test_limits_halve_at_g2(self):
        guard = SessionGuard(turns=25)
        self.assertFalse(guard.should_shed(Level.G0))
        self.assertTrue(guard.should_shed(Level.G2))


class TestCycles(unittest.TestCase):
    def _cycle(self, reversible=True):
        return Cycle("r-example", [
            Unit("reserve", reversible=reversible),
            Unit("notify", reversible=True),
        ])

    def test_idempotent_skip(self):
        ledger = IdempotencyLedger()
        cycle = self._cycle()
        cycle.begin()
        self.assertEqual(
            cycle.apply_next(ledger, "cal", "2026-12-09"), "applied")
        # A re-run of the same intended write is skipped, not duplicated.
        again = self._cycle()
        again.begin()
        self.assertEqual(
            again.apply_next(ledger, "cal", "2026-12-09"),
            "skipped-duplicate")

    def test_key_is_stable_and_specific(self):
        k1 = idempotency_key("r", "t", "o", "2026-12-09")
        k2 = idempotency_key("r", "t", "o", "2026-12-09")
        k3 = idempotency_key("r", "t", "o", "2026-12-10")
        self.assertEqual(k1, k2)
        self.assertNotEqual(k1, k3)

    def test_pause_rolls_back_reversible_cycle(self):
        ledger = IdempotencyLedger()
        cycle = self._cycle()
        cycle.begin()
        cycle.apply_next(ledger, "cal", "2026-12-09")
        self.assertIs(cycle.pause(), CycleState.ROLLED_BACK)
        self.assertFalse(any(u.applied for u in cycle.units))

    def test_pause_never_strands_irreversible_cycle(self):
        ledger = IdempotencyLedger()
        cycle = self._cycle(reversible=False)
        cycle.begin()
        cycle.apply_next(ledger, "mail", "2026-12-09")
        # The sent mail cannot be unsent: hand off for completion
        # instead of pretending a rollback happened.
        self.assertIs(cycle.pause(), CycleState.HANDED_OFF)

    def test_full_cycle_verifies(self):
        ledger = IdempotencyLedger()
        cycle = self._cycle()
        cycle.begin()
        cycle.apply_next(ledger, "cal", "2026-12-09")
        cycle.apply_next(ledger, "cal", "2026-12-09")
        self.assertIs(cycle.state, CycleState.COMMITTED)
        cycle.verify()
        self.assertIs(cycle.state, CycleState.VERIFIED)


class TestHandoff(unittest.TestCase):
    def test_single_writer(self):
        lock = WriterLock()
        self.assertTrue(lock.acquire("grok-bot"))
        self.assertFalse(lock.acquire("fallback"))
        lock.transfer("fallback")
        self.assertTrue(lock.acquire("fallback"))

    def test_package_renders_state(self):
        cycle = Cycle("r-example", [Unit("reserve")])
        package = HandoffPackage(
            cycles=[cycle], open_items=["approve invoice"],
            deadlines_7d=["2026-12-12 renewal"], writer="fallback")
        text = package.to_markdown()
        self.assertIn("Write authority: fallback", text)
        self.assertIn("r-example: PLANNED (0/1 units applied)", text)
        self.assertIn("2026-12-12 renewal", text)


if __name__ == "__main__":
    unittest.main()
