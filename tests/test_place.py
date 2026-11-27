"""The place of the panel window (`panel/place.py`) on stand-ins for `window_panel`, the panel COMP and the mapper:
it opens where the pars say, an open one comes to the front, and an open one writes its place back."""
from __future__ import annotations

from types import SimpleNamespace
from typing import Any, cast

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.panel.place import Place

import __main__

from .stand_ins import Value


class Window:
    """`window_panel`: its pars, its place while open, its pulses."""

    def __init__(self, isOpen: bool):
        self.isOpen, self.raised = isOpen, False
        self.x, self.y, self.contentWidth, self.contentHeight = 300, 150, 1280, 720
        self.par = SimpleNamespace(**{name: Value(0) for name in ("winw", "winh", "winoffsetx", "winoffsety")},
                                   winopen=SimpleNamespace(pulse=self.open))

    def asType(self, kind: object) -> Window:
        return self

    def open(self) -> None:
        self.isOpen = True

    def setForeground(self) -> bool:
        self.raised = True
        return True


class Pars(dict[str, Value]):
    """The pars of the mapper, by name and as attributes."""

    def __getattr__(self, name: str) -> Value:
        return self[name]


class World:
    def __init__(self, isOpen: bool):
        self.window = Window(isOpen)
        self.panel = SimpleNamespace(opex=lambda name: self.window, par=SimpleNamespace(w=Value(0), h=Value(0)))
        pars = {"Panelx": 410, "Panely": 240, "Panelwidth": 1100, "Panelheight": 600}
        self.mapper = SimpleNamespace(par=Pars({name: Value(value) for name, value in pars.items()}))
        self.place = Place(cast("Any", self.panel), lambda: cast("Any", self.mapper))

    def stored(self) -> dict[str, int]:
        return {name: par.val for name, par in self.mapper.par.items()}


@pytest.fixture
def lent(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(__main__, "windowCOMP", Window, raising=False)


def test_a_closed_window_opens_at_the_stored_place(lent: None) -> None:
    world = World(False)
    world.place.open()
    window = world.window.par
    assert (window.winoffsetx.val, window.winoffsety.val, window.winw.val, window.winh.val) == (410, 240, 1100, 600)
    assert (world.panel.par.w.val, world.panel.par.h.val) == (1100, 600)
    assert world.window.isOpen and not world.window.raised


def test_an_open_window_comes_to_the_front_where_it_is(lent: None) -> None:
    world = World(True)
    world.place.open()
    assert world.window.raised
    assert world.window.par.winw.val == 0


def test_an_open_window_stores_its_place_and_a_closed_one_nothing(lent: None) -> None:
    world = World(False)
    world.place.store()
    assert world.stored() == {"Panelx": 410, "Panely": 240, "Panelwidth": 1100, "Panelheight": 600}
    world.window.isOpen = True
    world.place.store()
    assert world.stored() == {"Panelx": 300, "Panely": 150, "Panelwidth": 1280, "Panelheight": 720}
