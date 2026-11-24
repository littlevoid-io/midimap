"""What the panel shows while its size changes (`panel/view.py`) on stand-ins for the panel COMP, its operators and
`run`: the last frame is held from the frame of a new size, the size reaches `webrender` a frame later, and the live
page shows once it reports that size."""
from __future__ import annotations

import logging
from types import SimpleNamespace
from typing import Any, cast

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.panel.view import View

import __main__


class Operator:
    """`cache_hold`, `webrender`, `window_panel`: pulses of `activepulse`, a closed window."""

    def __init__(self) -> None:
        self.pulses = 0
        self.isOpen = False
        self.par = SimpleNamespace(activepulse=SimpleNamespace(pulse=self.pulse))

    def asType(self, kind: object) -> Operator:
        return self

    def pulse(self) -> None:
        self.pulses += 1


class World:
    def __init__(self, monkeypatch: pytest.MonkeyPatch):
        self.operator, self.written, self.runs = Operator(), [], []
        for name in ("cacheTOP", "webrenderTOP", "windowCOMP"):
            monkeypatch.setattr(__main__, name, Operator, raising=False)
        monkeypatch.setattr(__main__, "run", lambda script, *args, **delays: self.runs.append((script, args)),
                            raising=False)
        self.panel = SimpleNamespace(width=1100, height=600, opex=lambda name: self.operator)
        self.view = View(cast("Any", self.panel), lambda name, value: self.written.append((name, value)),
                         lambda: ((0.0, 1.0), False), lambda: cast("Any", None), logging.getLogger("test"))

    def resize(self, width: int) -> None:
        """The panel is `width` wide; the resize settles."""
        self.panel.width = width
        self.view._resize.settle()


def test_a_new_size_holds_the_last_frame_first_and_reaches_webrender_a_frame_later(
        monkeypatch: pytest.MonkeyPatch) -> None:
    world = World(monkeypatch)
    world.resize(1300)
    assert (world.operator.pulses, world.written) == (1, [("Held", True)])
    assert world.runs == [("args[0].show(args[1])", (world.view, (1300, 600)))]
    world.view.show((1300, 600))
    assert world.written[-1] == ("Resolution", (1300, 600))


def test_more_sizes_while_held_take_no_new_frame_and_reach_webrender_at_once(monkeypatch: pytest.MonkeyPatch) -> None:
    world = World(monkeypatch)
    world.resize(1300)
    world.view.show((1300, 600))
    world.resize(1400)
    assert world.operator.pulses == 1
    assert world.written[-1] == ("Resolution", (1400, 600))


def test_the_live_page_shows_once_it_reports_the_size_applied(monkeypatch: pytest.MonkeyPatch) -> None:
    world = World(monkeypatch)
    world.resize(1300)
    world.view.show((1300, 600))
    world.resize(1400)
    world.view.painted((1300, 600))
    assert world.view.held
    world.view.painted((1400, 600))
    assert not world.view.held and world.written[-1] == ("Held", False)
