"""What the panel shows while its size changes (`panel/view.py`) on stand-ins for the panel COMP, its operators and
`run`: the last frame is held from the frame of a new size (only a frame of the page), the size reaches `webrender` a
frame later, and the live page shows once it reported that size and `webrender` holds a frame."""
from __future__ import annotations

import logging
from types import SimpleNamespace
from typing import Any, cast

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.panel.view import View

import __main__


class Operator:
    """`cache_hold`, `webrender`, `window_panel`: pulses of `activepulse`, the alpha of every sample, a closed
    window."""

    def __init__(self) -> None:
        self.pulses, self.alpha, self.isOpen = 0, 1.0, False
        self.par = SimpleNamespace(activepulse=SimpleNamespace(pulse=self.pulse))

    def asType(self, kind: object) -> Operator:
        return self

    def pulse(self) -> None:
        self.pulses += 1

    def sample(self, u: float, v: float) -> tuple[float, float, float, float]:
        return 0.0, 0.0, 0.0, self.alpha


class World:
    def __init__(self, monkeypatch: pytest.MonkeyPatch):
        self.operator, self.written, self.runs, self.repaints = Operator(), [], [], []
        for name in ("cacheTOP", "webrenderTOP", "windowCOMP"):
            monkeypatch.setattr(__main__, name, Operator, raising=False)
        monkeypatch.setattr(__main__, "run", lambda script, *args, **delays: self.runs.append(script), raising=False)
        self.panel = SimpleNamespace(width=1100, height=600, opex=lambda name: self.operator)
        self.view = View(cast("Any", self.panel), lambda name, value: self.written.append((name, value)),
                         lambda: self.repaints.append(1), lambda: cast("Any", None), logging.getLogger("test"))

    def resize(self, width: int) -> None:
        """The panel is `width` wide; the resize settles, its size reaches `webrender` a frame later."""
        self.panel.width = width
        self.view._resize.settle()
        self.view.show((width, 600))


def test_a_new_size_takes_the_live_frame_then_reaches_webrender_a_frame_later(monkeypatch: pytest.MonkeyPatch) -> None:
    world = World(monkeypatch)
    world.panel.width = 1300
    world.view._resize.settle()
    assert (world.operator.pulses, world.written) == (1, [("Held", True)])
    assert world.runs == ["args[0].show(args[1])"]
    world.view.show((1300, 600))
    assert world.written[-1] == ("Resolution", (1300, 600))
    assert world.runs[-1] == "args[0].look()"


def test_a_hold_of_a_texture_without_a_frame_keeps_the_frame_held_before(monkeypatch: pytest.MonkeyPatch) -> None:
    world = World(monkeypatch)
    world.operator.alpha = 0.0
    world.resize(1300)
    assert world.operator.pulses == 0
    assert world.view.held


def test_the_live_page_shows_once_reported_and_drawn(monkeypatch: pytest.MonkeyPatch) -> None:
    world = World(monkeypatch)
    world.resize(1300)
    world.operator.alpha = 0.0
    world.view.painted((1300, 600))
    world.view.look()
    assert world.view.held
    world.operator.alpha = 1.0
    world.view.look()
    assert not world.view.held and world.written[-1] == ("Held", False)
    assert world.repaints == []
