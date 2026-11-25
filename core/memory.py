"""Ports in memory (`storage.py`): the state of the mapper, the preset files and the undo stack, for the tests and for a
host without TouchDesigner. Targets and operators: `registry.py`."""
from __future__ import annotations

from collections.abc import Callable

from littlelib.midi.mapper.core.names import SUFFIXES
from littlelib.midi.mapper.core.storage import Texts


class MemoryStore:
    """`Store`: `table` is the map table; `flags` the toggles by par name (missing: off)."""

    def __init__(self, cells: list[list[str]] | None = None, **flags: bool):
        self.table = [list(line) for line in cells or []]
        self.flags = flags
        self.page, self.pages, self.layer, self.preset = 1, 0, 1, ""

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
    """`History`: `steps` done, in order, and those `undone`; a new step clears the undone. `live` False: the steps
    of a replaced mapper."""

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
