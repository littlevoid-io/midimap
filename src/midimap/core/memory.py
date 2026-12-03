"""Ports in memory (`storage.py`, `device.py`): the store, preset files, undo stack and device (on a `Clock`), for
the tests and for a host without TouchDesigner. Surface: `memorysurface.py`; targets and operators: `registry.py`."""
from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import TYPE_CHECKING

from midimap.core.clock import Clock
from midimap.core.names import SUFFIXES
from midimap.core.storage import Texts

if TYPE_CHECKING:
    from midimap.core.candidates import Pair
    from midimap.core.protocol import Mode
    from midimap.drivers.driver import Driver
    from midimap.drivers.midi import Message


class MemoryStore:
    """`Store`: `table` is the map table; `flags` the toggles by par name (missing: off); `choices` the menus and
    `numbers` the whole numbers by par name (missing: not set)."""

    def __init__(self, cells: list[list[str]] | None = None, **flags: bool):
        self.table = [list(line) for line in cells or []]
        self.flags = flags
        self.choices: dict[str, str] = {}
        self.numbers: dict[str, int] = {}
        self.page, self.pages, self.layer, self.preset = 1, 0, 1, ""
        self.mode: Mode = "edit"
        self.selected: list[str] = []

    def cells(self) -> list[list[str]]:
        return [list(line) for line in self.table]

    def fill(self, cells: list[list[str]]) -> None:
        self.table = [list(line) for line in cells]

    def flag(self, name: str) -> bool:
        return self.flags.get(name, False)

    def number(self, name: str) -> int:
        return self.numbers.get(name, 0)

    def choice(self, name: str) -> str:
        return self.choices.get(name, "")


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
    """`History`: `steps` done, in order, and `undone`; a new step clears `undone`. `alive` False: a replaced `Host`."""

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
    """`Device` on `driver`: `ticks` (relative encoders) and `connected` (a pair opens) as set, the LED floors of the
    driver; `choice` the ports set by hand (both empty: found by name), `inputs` and `outputs` the port names seen;
    `ports` the pair open (empty: closed) and `tried` every pair opened, in order; `status` the status shown, `sent`
    the messages sent, in order; `absent`: no device found (`missing`), `seeks` the times of `seek`; the clock of
    `Clock`."""

    def __init__(self, driver: Driver, ticks: bool = False, connected: bool = True, choice: Pair = ("in", "out")):
        super().__init__()
        self.driver, self.ticks, self.connected, self.choice = driver, ticks, connected, choice
        self.inputs: list[str] = []
        self.outputs: list[str] = []
        self.ports: Pair = ("", "")
        self.tried: list[Pair] = []
        self.status = ""
        self.sent: list[Message] = []
        self.absent = False
        self.seeks: list[float] = []

    def current(self) -> Driver:
        return self.driver

    def relative(self) -> bool:
        return self.ticks

    def floors(self) -> Mapping[str, float]:
        return self.driver.SUPPORT.floors

    def send(self, messages: list[Message]) -> None:
        self.sent += messages

    def chosen(self) -> Pair:
        return self.choice

    def scan(self, then: Callable[[list[str], list[str]], None]) -> None:
        then(list(self.inputs), list(self.outputs))

    def open(self, ports: Pair, then: Callable[[bool], None]) -> None:
        self.ports = ports
        self.tried.append(ports)
        then(self.connected)

    def close(self) -> None:
        self.ports = ("", "")

    def show(self, status: str) -> None:
        self.status = status

    def missing(self) -> bool:
        return self.absent

    def seek(self) -> None:
        self.seeks.append(self.time)
