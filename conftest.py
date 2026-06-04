"""Shared pytest fixtures: an injectable fake clock and an example builder.

Both fixtures are stdlib-only. The clock is an *injected dependency*, not a
global patch: code under test should accept a `Clock` (anything with `now()`)
and call it, so tests can hand it a `FakeClock` and control time deterministically.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

import pytest


class Clock(Protocol):
    """A time source. Production code depends on this, not on `time.time`."""

    def now(self) -> float:
        """Return the current time as a float (seconds, epoch-style)."""
        ...


@dataclass
class FakeClock:
    """A controllable Clock for tests. Set or advance time explicitly."""

    _now: float = 0.0

    def now(self) -> float:
        return self._now

    def set(self, value: float) -> None:
        self._now = value

    def advance(self, seconds: float) -> None:
        self._now += seconds


@pytest.fixture
def clock() -> FakeClock:
    """A FakeClock starting at t=0. Inject it where code needs the time."""
    return FakeClock()


# --- Example builder/factory pattern -------------------------------------------------
# A minimal, dependency-free factory. Swap the dict for your real model
# (dataclass/pydantic) once the problem is scoped; the call-with-overrides shape
# is the point.


@dataclass
class RecordBuilder:
    """Builds dict 'records' with sensible defaults and per-call overrides."""

    seq: int = 0
    defaults: dict[str, object] = field(default_factory=lambda: {"name": "example", "value": 0})

    def build(self, **overrides: object) -> dict[str, object]:
        self.seq += 1
        return {"id": self.seq, **self.defaults, **overrides}


@pytest.fixture
def make_record() -> RecordBuilder:
    """Example factory fixture: `make_record.build(value=5)` -> a fresh record."""
    return RecordBuilder()
