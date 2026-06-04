"""Smoke test proving the harness is warm: the injectable clock works."""

from __future__ import annotations

from conftest import Clock, FakeClock, RecordBuilder


def test_clock_advances(clock: FakeClock) -> None:
    assert clock.now() == 0.0
    clock.advance(5)
    assert clock.now() == 5.0
    clock.advance(2.5)
    assert clock.now() == 7.5


def test_clock_is_injectable(clock: FakeClock) -> None:
    """A function that takes a clock dependency reads time through it."""

    def seconds_since(start: float, c: Clock) -> float:
        return c.now() - start

    clock.set(100.0)
    assert seconds_since(90.0, clock) == 10.0


def test_builder_fixture(make_record: RecordBuilder) -> None:
    a = make_record.build()
    b = make_record.build(value=5)
    assert a == {"id": 1, "name": "example", "value": 0}
    assert b == {"id": 2, "name": "example", "value": 5}
