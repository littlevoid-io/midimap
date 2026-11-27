"""When the held frame of the panel gives way to the live page (`panel/stall.py`): a size counts as painted 1 px off,
a frame shows by its alpha, a hold takes only a live frame, and the looks release, ask for repaints and end."""
from __future__ import annotations

from typing import Any, cast

from littlelib.midi.mapper.panel.stall import (
    INTERVAL,
    LIMIT,
    WAIT,
    Release,
    framed,
    near,
)


class Render:
    """`sample` gives the alpha `alpha` at every point."""

    def __init__(self, alpha: float):
        self.alpha = alpha
        self.points: list[tuple[float, float]] = []

    def sample(self, u: float, v: float) -> tuple[float, float, float, float]:
        self.points.append((u, v))
        return 0.1, 0.1, 0.1, self.alpha


def expecting(size: tuple[int, int] = (1100, 600)) -> Release:
    """A hold of a live frame, its size at the TOP at 0 ms."""
    release = Release()
    release.hold(True)
    release.expect(size, 0)
    return release


def test_a_size_one_pixel_off_counts_as_painted() -> None:
    assert near((1101, 599), (1100, 600))
    assert not near((1114, 615), (1130, 624))


def test_a_frame_shows_by_its_alpha() -> None:
    assert framed(cast("Any", Render(1.0)))
    assert not framed(cast("Any", Render(0.0)))


def test_a_hold_takes_a_live_frame_only_and_only_once() -> None:
    release = Release()
    assert not release.hold(False)
    assert release.held
    release = Release()
    assert release.hold(True)
    assert not release.hold(True)


def test_the_live_page_shows_once_its_size_is_reported_and_the_top_holds_a_frame() -> None:
    release = expecting()
    assert release.look(True, 16) == "wait"
    assert not release.painted((1000, 600), 20)
    assert not release.painted((1100, 600), 30)
    assert release.look(False, 33) == "wait"
    assert release.look(True, 50) == "release"
    assert not release.held and release.expected is None


def test_a_page_without_a_frame_is_asked_to_repaint_after_the_wait_at_most_every_interval() -> None:
    release = expecting()
    steps = [release.look(False, now) for now in (16, WAIT, WAIT + 16, WAIT + INTERVAL)]
    assert steps == ["wait", "repaint", "wait", "repaint"]


def test_looks_end_at_the_limit_with_the_frame_held_and_a_report_starts_them_again() -> None:
    release = expecting()
    assert release.look(False, LIMIT) == "stalled"
    assert release.held
    assert release.painted((1100, 600), LIMIT + 100)
    assert release.look(True, LIMIT + 116) == "release"


def test_each_new_size_starts_the_bounds_again_and_no_second_round_of_looks() -> None:
    release = expecting()
    assert not release.expect((1200, 600), LIMIT - 10)
    assert release.look(False, LIMIT + 10) == "wait"
    assert not release.painted((1100, 600), LIMIT + 20)
    assert release.look(True, LIMIT + 30) == "wait"
