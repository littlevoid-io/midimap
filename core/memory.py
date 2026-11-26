"""Ports in memory (`storage.py`, `device.py`, `surface.py`): mapper state, preset files, undo stack, device (on a
`Clock`) and surface, for the tests and for a host without TouchDesigner. Targets and operators: `registry.py`."""
from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import TYPE_CHECKING

from littlelib.midi.mapper.core.clock import Clock
from littlelib.midi.mapper.core.names import SUFFIXES
from littlelib.midi.mapper.core.storage import Texts

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.device import Driver
    from littlelib.midi.mapper.core.params import Binding
    from littlelib.midi.mapper.core.protocol import Mode, ToPage
    from littlelib.midi.mapper.drivers.settings import Message


class MemoryStore:
    """`Store`: `table` is the map table; `flags` the toggles by par name (missing: off)."""

    def __init__(self, cells: list[list[str]] | None = None, **flags: bool):
        self.table = [list(line) for line in cells or []]
        self.flags = flags
        self.page, self.pages, self.layer, self.preset = 1, 0, 1, ""
        self.mode: Mode = "edit"
        self.selected: list[str] = []

    def cells(self) -> list[list[str]]:
        return [list(line) for line in self.table]

    def fill(self, cells: list[list[str]]) -> None:
        self.table = [list(line) for line in cells]

    def flag(self, name: str) -> bool:
        return self.flags.get(name, False)


class MemoryFiles:
    """`Files`: `texts` by file name (`<name>.map.tsv`, `<name>.values.tsv`)."""

    def __init__(self, texts: dict[str, str] | None = None):
        self.texts = dict(texts or {})

    def names(self) -> list[str]:
        return list(self.texts)

    def read(self, name: str) -> Texts:
        mapText, valuesText = (self.texts.get(file) for file in _files(name))
        return mapText, valuesText

    def write(self, name: str, texts: Texts) -> None:
        for file, text in zip(_files(name), texts, strict=True):
            if text is not None:
                self.texts[file] = text

    def remove(self, name: str) -> None:
        for file in _files(name):
            self.texts.pop(file, None)

    def move(self, name: str, new: str) -> None:
        for file, target in zip(_files(name), _files(new), strict=True):
            if file in self.texts:
                self.texts[target] = self.texts.pop(file)


def _files(name: str) -> list[str]:
    return [f"{name}{suffix}" for suffix in SUFFIXES]


class MemoryHistory:
    """`History`: `steps` done, in order, and `undone`; a new step clears `undone`. `alive` False: a replaced mapper."""

    def __init__(self) -> None:
        self.steps: list[tuple[str, Callable[[bool], None]]] = []
        self.undone: list[tuple[str, Callable[[bool], None]]] = []
        self.alive = True

    def record(self, name: str, restore: Callable[[bool], None]) -> None:
        self.steps.append((name, restore))
        self.undone.clear()

    def live(self) -> bool:
        return self.alive

    def undo(self) -> None:
        step = self.steps.pop()
        step[1](True)
        self.undone.append(step)

    def redo(self) -> None:
        step = self.undone.pop()
        step[1](False)
        self.steps.append(step)


class MemoryDevice(Clock):
    """`Device` on `driver`: `ticks` (relative encoders) and `connected` (the ports open) as set, the LED floors of the
    driver; `status` the status shown, `sent` the messages sent, in order; the clock of `Clock`."""

    def __init__(self, driver: Driver, ticks: bool = False, connected: bool = True):
        super().__init__()
        self.driver, self.ticks, self.connected = driver, ticks, connected
        self.status, self.opened = "", False
        self.sent: list[Message] = []

    def current(self) -> Driver:
        return self.driver

    def relative(self) -> bool:
        return self.ticks

    def floors(self) -> Mapping[str, float]:
        return self.driver.SUPPORT.floors

    def send(self, messages: list[Message]) -> None:
        self.sent += messages

    def open(self, then: Callable[[bool], None]) -> None:
        self.opened = True
        then(self.connected)

    def close(self) -> None:
        self.opened = False

    def show(self, status: str) -> None:
        self.status = status


class MemorySurface:
    """`Surface`: `binds` holds the bindings of each bind; `cells` the last state table; `messages` what every page
    got, `panel` what the page of the panel got alone."""

    def __init__(self) -> None:
        self.binds: list[list[list[Binding]]] = []
        self.cells: list[list[str]] = []
        self.messages: list[ToPage] = []
        self.panel: list[ToPage] = []

    def bound(self, pages: list[list[Binding]], page: int) -> None:
        self.binds.append(pages)

    def shown(self, cells: list[list[str]]) -> None:
        self.cells = cells

    def send(self, message: ToPage) -> None:
        self.messages.append(message)

    def sendPanel(self, message: ToPage) -> None:
        self.panel.append(message)
