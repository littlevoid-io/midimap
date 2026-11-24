"""The preset folder of the `mapper` COMP (`docs/presets.md`): its path and listing, the files written from the
mapper, the live state's files, deleted files and the rename pass. The current preset: `library.py`."""
from __future__ import annotations

import os
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING

import littlelib.td as td
from littlelib.midi.mapper.comp.captures import capture
from littlelib.midi.mapper.comp.files import (
    Texts,
    removePreset,
    renamePresets,
    writePreset,
)
from littlelib.midi.mapper.core.actions import isAction
from littlelib.midi.mapper.core.names import LIVE, listed, taken
from littlelib.midi.mapper.core.presets import cellsText, valueCells
from littlelib.midi.mapper.core.rows import toCells

if TYPE_CHECKING:
    from littlelib.midi.mapper.comp.mapping import Mapping


class Folder:
    """`names`: the named presets in the folder (both files), listed at start, before each preset action and with each
    `state` message (`scan`). `taken`: the stems with any preset file. `note`: the last thing to tell about presets,
    for the status line."""

    def __init__(self, ownerComp: COMP, mapping: Mapping):
        self._comp, self._map = ownerComp, mapping
        self.names: list[str] = []
        self.taken: set[str] = set()
        self.note = ""

    def path(self) -> Path:
        """The folder of `Presetfolder`, from the project folder when relative; empty: the project folder."""
        return Path(td.project.folder, self._comp.par.Presetfolder.eval())

    def keepLive(self) -> None:
        """Writes the mapper into the files of the live state."""
        self.note = ""
        self._write(LIVE, {})

    def retarget(self, pairs: dict[str, str]) -> list[str]:
        """Applies the renames (old to new) the live map followed to both files of every preset in the folder and of
        the live state (`docs/renames.md`); returns the presets written. One with a collision or an invalid file is
        skipped and stays unchanged."""
        if not pairs:
            return []
        self.scan()
        changed, skipped = renamePresets(self.path(), [*self.names, LIVE], pairs)
        if changed or skipped:
            skips = f"; skipped {', '.join(skipped)}" if skipped else ""
            self.note = f"Renamed {len(pairs)} targets in {len(changed)} presets{skips}"
        return changed

    def _write(self, name: str, stored: dict[str, str]) -> bool:
        """Writes the map rows and the values of their targets as the files of `name` whose text changed; False on an
        `OSError`. A `stored` text that reads as the current value is kept."""
        values = capture(self._map, self._parameters(), stored)
        texts = (cellsText(toCells(self._map.rows)), cellsText(valueCells(values)))
        title = "Live state" if name == LIVE else f"Preset {name}"
        return self._attempt(f"{title} not saved", writePreset, self.path(), name, texts)

    def _drop(self, removed: tuple[str, Texts], restore: bool) -> None:
        """Deletes both files of a deleted preset, or writes them back (`restore`: an undo); lists the folder."""
        name, texts = removed
        if restore:
            self._attempt(f"Preset {name} not restored", writePreset, self.path(), name, texts)
        else:
            self._attempt(f"Preset {name} not deleted", removePreset, self.path(), name)
        self.scan()

    def _parameters(self) -> list[str]:
        """The parameter targets of the map rows."""
        return [row.target for row in self._map.rows if not isAction(row.target)]

    def _attempt(self, failure: str, action: Callable[..., object], *args: object) -> bool:
        """Runs a file action; an `OSError` goes to `note` after `failure`: False."""
        try:
            action(*args)
        except OSError as error:
            self.note = f"{failure}: {error}"
            return False
        return True

    def scan(self) -> None:
        """Lists the folder: `names`, `taken`."""
        folder = self.path()
        files = os.listdir(folder) if folder.is_dir() else []
        self.names, self.taken = listed(files), taken(files)
