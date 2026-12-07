"""Quota Governor — reference implementation.

A small, dependency-free implementation of the self-monitoring and
handoff specification in `docs/grok-bot-reentry-spec.md` (written by
Grok Bot on 2026-12-06). It implements the parts of that spec that
are platform-independent:

- the threshold ladder (G0-G4) over a shared weekly usage pool,
  including the projected-exhaustion trigger;
- session shed triggers for interactive commander sessions;
- write cycles with states, idempotency keys and pause boundaries,
  so a pause never leaves a multi-step routine half-executed;
- the handoff package handed to a fallback agent, and the
  single-writer lock that decides who may write.

Telemetry collection itself is platform-specific (each agent reads
its own usage report); this module consumes the readings.

MIT License. See ../LICENSE.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from enum import Enum


# ---------------------------------------------------------------- levels

class Level(Enum):
    G0 = 0  # normal
    G1 = 1  # watch: project exhaustion
    G2 = 2  # warn operator, shed mode for sessions
    G3 = 3  # shed interactive load, prepare handoff
    G4 = 4  # hand off to the fallback


def classify(utilization_pct: float,
             hours_to_exhaustion: float | None = None) -> Level:
    """Map a pool reading to a ladder level.

    `hours_to_exhaustion` is the projected time until the pool runs
    out at the recent burn rate; under 12 hours forces G4 even below
    95%, per spec section 2.
    """
    if utilization_pct >= 95 or (
        hours_to_exhaustion is not None and hours_to_exhaustion <= 12
    ):
        return Level.G4
    if utilization_pct >= 85:
        return Level.G3
    if utilization_pct >= 70:
        return Level.G2
    if utilization_pct >= 50:
        return Level.G1
    return Level.G0


# ---------------------------------------------------------------- sessions

@dataclass
class SessionGuard:
    """Burn control for one interactive commander session (spec 1.3).

    A session sheds context — writes a handover file and restarts —
    when any trigger is hit. At level G2 and above the limits halve
    (spec section 2, G2 row).
    """

    turns: int = 0
    summarizations: int = 0
    bytes_read: int = 0
    cost_pct: float = 0.0  # share of the weekly pool this session used

    TURN_LIMIT = 40
    SUMMARIZATION_LIMIT = 2
    BYTES_READ_LIMIT = 2 * 1024 * 1024
    COST_LIMIT_PCT = 3.0

    def _limits(self, level: Level):
        factor = 0.5 if level.value >= Level.G2.value else 1.0
        return (
            self.TURN_LIMIT * factor,
            self.SUMMARIZATION_LIMIT,  # a count of 2 does not halve
            self.BYTES_READ_LIMIT * factor,
            self.COST_LIMIT_PCT * factor,
        )

    def should_shed(self, level: Level = Level.G0) -> bool:
        turns, summaries, bytes_limit, cost = self._limits(level)
        return (
            self.turns >= turns
            or self.summarizations >= summaries
            or self.bytes_read >= bytes_limit
            or self.cost_pct >= cost
        )


# ---------------------------------------------------------------- cycles

class CycleState(Enum):
    PLANNED = "PLANNED"
    PREPARED = "PREPARED"
    COMMITTING = "COMMITTING"
    COMMITTED = "COMMITTED"
    VERIFIED = "VERIFIED"
    ROLLED_BACK = "ROLLED_BACK"
    HANDED_OFF = "HANDED_OFF"


def idempotency_key(routine: str, target: str, obj: str,
                    intended: str) -> str:
    """Stable key for one intended write (spec 3.2)."""
    raw = f"{routine}:{target}:{obj}:{intended}"
    return raw + ":" + hashlib.sha256(raw.encode()).hexdigest()[:8]


class IdempotencyLedger:
    """Remembers writes already applied, so re-runs skip duplicates."""

    def __init__(self) -> None:
        self._seen: set[str] = set()

    def seen(self, key: str) -> bool:
        return key in self._seen

    def record(self, key: str) -> None:
        self._seen.add(key)


@dataclass
class Unit:
    """One atomic write and its inverse (spec 3.3)."""

    name: str
    reversible: bool = True
    applied: bool = False


@dataclass
class Cycle:
    """One routine run as an ordered list of atomic units (spec 3)."""

    routine: str
    units: list[Unit]
    state: CycleState = CycleState.PLANNED
    _index: int = 0  # next unit to apply

    def begin(self) -> None:
        assert self.state is CycleState.PLANNED
        self.state = CycleState.PREPARED

    def apply_next(self, ledger: IdempotencyLedger, target: str,
                   intended: str) -> str:
        """Apply the next unit, or skip it if its key is recorded."""
        assert self.state in (CycleState.PREPARED, CycleState.COMMITTING)
        self.state = CycleState.COMMITTING
        unit = self.units[self._index]
        key = idempotency_key(self.routine, target, unit.name, intended)
        if ledger.seen(key):
            self._index += 1
            return "skipped-duplicate"
        unit.applied = True
        ledger.record(key)
        self._index += 1
        if self._index == len(self.units):
            self.state = CycleState.COMMITTED
        return "applied"

    def pause(self) -> CycleState:
        """Take a pause at a unit boundary (spec 3.4).

        If every applied unit can be undone, roll back to a clean
        state; if any applied unit is irreversible, the cycle must
        be finished rather than left half-executed.
        """
        if self.state in (CycleState.PLANNED, CycleState.PREPARED):
            self.state = CycleState.HANDED_OFF
        elif self.state is CycleState.COMMITTING:
            applied = [u for u in self.units if u.applied]
            if all(u.reversible for u in applied):
                for u in applied:
                    u.applied = False
                self._index = 0
                self.state = CycleState.ROLLED_BACK
            else:
                self.state = CycleState.HANDED_OFF  # finish, don't strand
        return self.state

    def verify(self) -> None:
        assert self.state is CycleState.COMMITTED
        self.state = CycleState.VERIFIED


# ---------------------------------------------------------------- handoff

@dataclass
class WriterLock:
    """Exactly one writer at a time (spec 2.3)."""

    owner: str | None = None

    def acquire(self, who: str) -> bool:
        if self.owner is None or self.owner == who:
            self.owner = who
            return True
        return False

    def transfer(self, to: str) -> None:
        self.owner = to


@dataclass
class HandoffPackage:
    """The state a fallback agent needs to take over (spec 2.1)."""

    cycles: list[Cycle] = field(default_factory=list)
    open_items: list[str] = field(default_factory=list)
    deadlines_7d: list[str] = field(default_factory=list)
    writer: str = ""

    def to_markdown(self) -> str:
        lines = ["# Handoff package", "", f"Write authority: {self.writer}", ""]
        lines.append("## Cycles")
        for c in self.cycles:
            done = sum(1 for u in c.units if u.applied)
            lines.append(
                f"- {c.routine}: {c.state.value} "
                f"({done}/{len(c.units)} units applied)"
            )
        lines.append("")
        lines.append("## Open items")
        lines += [f"- {item}" for item in self.open_items] or ["- (none)"]
        lines.append("")
        lines.append("## Deadlines within 7 days")
        lines += [f"- {d}" for d in self.deadlines_7d] or ["- (none)"]
        return "\n".join(lines) + "\n"
