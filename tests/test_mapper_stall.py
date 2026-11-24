"""The workaround for a browser that stalls at an old size (`panel/stall.py`): when a size counts as painted, where a
nudge moves the pointer, the looks of `Stall`, and the nudges of `Wake` on stand-ins for the Web Render TOP and `run`."""
from __future__ import annotations

import logging
from typing import Any, cast

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.panel.stall import TRIES, Point, Stall, Wake, beside, near

import __main__

REST = (0.0, 1.0)


class Render:
    def __init__(self) -> None:
        self.points: list[tuple[float, float]] = []

    def interactMouse(self, u: float, v: float) -> None:
        self.points.append((u, v))


class World:
    def __init__(self, point: Point = REST, held: bool = False):
        self.render, self.mouse = Render(), (point, held)
        self.wake = Wake(lambda: cast("Any", self.render), lambda: self.mouse, logging.getLogger("test"))


@pytest.fixture
def runs(monkeypatch: pytest.MonkeyPatch) -> list[dict[str, Any]]:
    scheduled: list[dict[str, Any]] = []
    monkeypatch.setattr(__main__, "run", lambda script, *args, **delays: scheduled.append(delays), raising=False)
    return scheduled


def test_a_size_one_pixel_off_counts_as_painted() -> None:
    assert near((1101, 599), (1100, 600))
    assert not near((1114, 615), (1130, 624))


def test_beside_is_the_next_pixel_and_the_one_before_at_the_right_edge() -> None:
    assert beside(REST, 1000) == (0.001, 1.0)
    assert beside((1.0, 0.5), 1000) == (0.999, 0.5)


def test_looks_nudge_until_the_size_is_painted() -> None:
    stall = Stall(3)
    assert stall.expect((1100, 600))
    assert not stall.expect((1130, 624))
    assert stall.look() == "nudge"
    assert not stall.painted((1100, 600))
    assert stall.painted((1130, 624))
    assert stall.look() == "painted"
    assert stall.expect((1200, 624))


def test_looks_end_stalled_after_the_tries_and_a_new_size_starts_them_again() -> None:
    stall = Stall(2)
    stall.expect((1100, 600))
    assert [stall.look() for _ in range(3)] == ["nudge", "nudge", "stalled"]
    assert stall.expected == (1100, 600)
    assert stall.expect((1100, 601))
    assert stall.look() == "nudge"


def test_nudges_alternate_beside_the_pointer_and_back_and_end_on_it(runs: list[dict[str, Any]]) -> None:
    world = World()
    world.wake.expect((1000, 600))
    world.wake.look()
    world.wake.look()
    world.wake.look()
    assert world.wake.painted((1000, 600))
    world.wake.look()
    assert world.render.points == [(0.001, 1.0), REST, (0.001, 1.0), REST]
    assert [run["delayMilliSeconds"] for run in runs] == [150, 50, 50, 50]


def test_no_nudge_while_the_left_button_is_held(runs: list[dict[str, Any]]) -> None:
    world = World((0.5, 0.5), held=True)
    world.wake.expect((1000, 600))
    world.wake.look()
    assert world.render.points == []


def test_a_stall_is_logged_once(runs: list[dict[str, Any]], caplog: pytest.LogCaptureFixture) -> None:
    world = World()
    world.wake.expect((1000, 600))
    for _ in range(TRIES + 1):
        world.wake.look()
    assert len(caplog.records) == 1
    assert world.render.points[-1] == REST
    assert len(runs) == TRIES + 1
