"""The size of the page of the panel (`panel/size.py`): clamping and the pace of a resize, on a stand-in for the panel
COMP and for `run`."""
from __future__ import annotations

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
    """The panel COMP: its pixel size."""

    def __init__(self, width: int, height: int):
        self.width, self.height = width, height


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



def test_a_drag_redraws_at_most_every_interval_and_once_after_its_last_change() -> None:
    """Changes every 16 ms (a frame) up to 496 ms; each apply runs in the first frame its wait is over."""
    pace, due, applies = Pace(100), None, []
    for now in range(0, 1000, 16):
        if due is not None and now >= due:
            pace.applied(now)
            applies.append(now)
            due = None
        wait = pace.wait(now) if now < 500 else None
        if wait is not None:
            due = now + wait
    assert applies == [16, 128, 240, 352, 464, 576]


def test_a_resize_made_again_has_no_apply_waiting(runs: list[dict[str, Any]]) -> None:
    World(Panel(1100, 600)).resize.changed()
    World(Panel(1100, 600)).resize.changed()
    assert [run["delayMilliSeconds"] for run in runs] == [0, 0]
