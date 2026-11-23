"""The preset folder of the `surface` COMP (`docs/presets.md`): its listing, the current preset with its files in
memory, and the file actions new, save, rename and delete. Recall, reset and the rename pass: `presets.py`."""
from __future__ import annotations

import os
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING

import littlelib.td as td
from littlelib.midi.surface.comp.captures import capture
from littlelib.midi.surface.comp.files import (
    Texts,
    movePreset,
    parsedPreset,
    readPreset,
    removePreset,
    writePreset,
)
from littlelib.midi.surface.comp.marks import Marks
from littlelib.midi.surface.core.names import freeName, listed, nameNote
from littlelib.midi.surface.core.presets import cellsText, valueCells
from littlelib.midi.surface.core.rows import isAction, toCells
from littlelib.utils.params.params import setIfChanged

if TYPE_CHECKING:
    from littlelib.midi.surface.comp.mapping import Mapping
    from littlelib.midi.surface.core.rows import Row


class Library:
    """The current preset is the par `Preset`; a name without files in the folder counts as none. Its files are read
    into memory at start, recall, new and save; `marks` compares the surface with them. `note`: the last thing to
    tell about presets, for the status line."""

    def __init__(self, ownerComp: COMP, mapping: Mapping, flush: Callable[[], None]):
        self._comp, self._map, self._flush = ownerComp, mapping, flush
        self.marks = Marks(mapping)
        self.names: list[str] = []
        self.current = ""
        self._values: dict[str, str] = {}
        self.note = ""

    def path(self) -> Path | None:
        """The folder of `Presetfolder`, from the project folder when relative; None while it is empty: presets off."""
        text = self._comp.par.Presetfolder.eval()
        return Path(td.project.folder, text) if text else None

    def create(self) -> None:
        """Saves the surface as the first free `preset<n>`, which becomes current."""
        self._list()
        folder = self.path()
        if folder is not None:
            self._keep(folder, freeName(self.names), {})

    def save(self) -> None:
        """Writes the surface into the files of the current preset."""
        folder = self.path()
        if folder is not None and self.current:
            self._keep(folder, self.current, self._values)

    def nameNote(self, name: str) -> str:
        """Why the current preset cannot be renamed to `name`; empty when it can."""
        return nameNote(name, [other for other in self.names if other != self.current])

    def rename(self, name: str) -> None:
        """Renames both files of the current preset; it stays current under `name`. A refused name goes to `note`."""
        folder = self.path()
        if folder is None or not self.current:
            return
        self.note = self.nameNote(name)
        if not self.note and self._attempt(f"Preset {self.current} not renamed", movePreset, folder, self.current, name):
            self._choose(name)

    def delete(self) -> None:
        """Deletes both files of the current preset at once, as one undo step that holds their texts. No preset is
        current after it; map and values stay."""
        folder = self.path()
        if folder is None or not self.current:
            return
        name, self.note = self.current, ""
        td.ui.undo.startBlock("Delete preset")
        td.ui.undo.addCallback(self._undelete, (folder, name, readPreset(folder, name)))
        td.ui.undo.endBlock()
        self._remove(folder, name)

    def _keep(self, folder: Path, name: str, stored: dict[str, str]) -> None:
        """Writes the map rows and the values of their targets as the preset `name`, the files whose text changed;
        it becomes current. A `stored` text that reads as the current value is kept."""
        values = capture(self._map, self._parameters(), stored)
        texts = (cellsText(toCells(self._map.rows)), cellsText(valueCells(values)))
        self.note = ""
        if self._attempt(f"Preset {name} not saved", writePreset, folder, name, texts):
            self._choose(name)

    def _parameters(self) -> list[str]:
        """The parameter targets of the map rows."""
        return [row.target for row in self._map.rows if not isAction(row.target)]

    def _undelete(self, isUndo: bool, step: tuple[Path, str, Texts]) -> None:
        folder, name, texts = step
        if not self._map.live():
            return
        if not isUndo:
            self._remove(folder, name)
        elif self._attempt(f"Preset {name} not restored", writePreset, folder, name, texts):
            self._choose(name)

    def _remove(self, folder: Path, name: str) -> None:
        if self._attempt(f"Preset {name} not deleted", removePreset, folder, name):
            self._choose("" if name == self.current else self.current)

    def _attempt(self, failure: str, action: Callable[..., object], *args: object) -> bool:
        """Runs a file action; an `OSError` goes to `note` after `failure`: False."""
        try:
            action(*args)
        except OSError as error:
            self.note = f"{failure}: {error}"
            return False
        return True

    def _list(self) -> None:
        folder = self.path()
        self.names = listed(os.listdir(folder)) if folder is not None and folder.is_dir() else []

    def _load(self, name: str) -> None:
        """Lists the folder; `name` becomes current with its files in memory. An invalid file is left out, with a
        note."""
        self._list()
        folder = self.path()
        self.current = name if folder is not None and name in self.names else ""
        rows: list[Row] | None = None
        self._values = {}
        if folder is not None and self.current:
            try:
                rows, self._values = parsedPreset(folder, name)
            except (OSError, ValueError) as error:
                self.note = f"Preset {name}: {error}"
        self.marks.set(self.current, rows, self._values)

    def _choose(self, name: str) -> None:
        """`_load`; `Preset` shows the current preset, the state table its marks."""
        self._load(name)
        setIfChanged(self._comp.par.Preset, "val", self.current)
        self._flush()
