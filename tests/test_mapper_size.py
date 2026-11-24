"""The size of the panel and of its page (`panel/size.py`): clamping, the pace of a resize, and the opening of the
viewer, on a stand-in for the panel COMP and for `run`."""
from __future__ import annotations

from types import SimpleNamespace
from typing import Any, cast

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.panel.size import (
    MAXIMUM,
    MINIMUM,
    THROTTLE,
    Pace,
    Resize,
    clamp,
)

import __main__


class Panel:
    """The panel COMP: its pixel size, `w`, `h`, whether its viewer is open, the viewers opened."""

    def __init__(self, width: int, height: int, isOpen: bool = False):
        self.width, self.height = width, height
        self.par = SimpleNamespace(w=SimpleNamespace(val=0), h=SimpleNamespace(val=0))
        self.panel = SimpleNamespace(winopen=SimpleNamespace(val=int(isOpen)))
        self.viewers = 0

    def openViewer(self) -> None:
        self.viewers += 1


class World:
    def __init__(self, panel: Panel):
        self.panel = panel
        self.applied: list[tuple[int, int]] = []
        self.resize = Resize(cast("Any", panel), self.applied.append)


@pytest.fixture
def runs(monkeypatch: pytest.MonkeyPatch) -> list[dict[str, Any]]:
    """The runs scheduled, with their delays; none runs."""
    scheduled: list[dict[str, Any]] = []
    monkeypatch.setattr(__main__, "run", lambda script, *args, **delays: scheduled.append(delays), raising=False)
    return scheduled


@pytest.mark.parametrize(("width", "height", "size"), [
    (1100.4, 599.6, (1100, 600)),
    (0, 3, (MINIMUM, MINIMUM)),
    (20000, 9000, (MAXIMUM, MAXIMUM)),
])
def test_the_page_takes_the_pixel_size_of_the_panel_within_limits(width: float, height: float,
                                                                  size: tuple[int, int]) -> None:
    assert clamp(width, height) == size


def test_a_resize_applies_at_once_then_at_most_every_interval_and_once_after_the_last_change() -> None:
    pace = Pace(100)
    assert pace.wait(0) == 0
    assert pace.wait(5) is None
    pace.applied(10)
    assert pace.wait(40) == 70
    assert pace.wait(80) is None
    pace.applied(110)
    assert pace.wait(500) == 0


def test_changes_while_an_apply_waits_schedule_one_run(runs: list[dict[str, Any]]) -> None:
    world = World(Panel(1100, 600))
    world.resize.changed()
    world.resize.changed()
    assert len(runs) == 1
    assert runs[0]["delayMilliSeconds"] == 0 and runs[0]["wallTime"]


def test_settle_hands_on_a_new_size_only(runs: list[dict[str, Any]]) -> None:
    world = World(Panel(1100, 600))
    assert world.resize.size == (1100, 600)
    world.resize.settle()
    assert world.applied == []
    world.panel.width = 1650
    world.resize.settle()
    assert world.applied == [(1650, 600)]
    world.resize.changed()
    assert 0 < runs[0]["delayMilliSeconds"] <= THROTTLE


def test_a_closed_viewer_opens_at_the_size_given(runs: list[dict[str, Any]]) -> None:
    world = World(Panel(800, 400))
    world.resize.open((1100, 600))
    assert (world.panel.par.w.val, world.panel.par.h.val) == (1100, 600)
    assert world.panel.viewers == 1
    assert len(runs) == 1


def test_an_open_viewer_comes_to_the_front_at_its_size(runs: list[dict[str, Any]]) -> None:
    world = World(Panel(1400, 900, isOpen=True))
    world.resize.open((1100, 600))
    assert (world.panel.par.w.val, world.panel.par.h.val) == (0, 0)
    assert world.panel.viewers == 1
