"""The preset folder of the `mapper` COMP (`docs/presets.md`) on the `Files` port: its listing, the files written
from the mapper, the live state's files, deleted files and the rename pass. The current preset: `library.py`."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from littlelib.midi.mapper.comp.captures import capture
from littlelib.midi.mapper.core.actions import isAction
from littlelib.midi.mapper.core.names import LIVE, listed, taken
from littlelib.midi.mapper.core.presets import cellsText, valueCells
from littlelib.midi.mapper.core.rows import toCells
from littlelib.midi.mapper.core.texts import renamePresets

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.mapping import Mapping
    from littlelib.midi.mapper.core.ports import Files, Texts


class Folder:
    """`names`: the named presets in the folder (both files), listed at start, before each preset action and with each
    `state` message (`scan`). `taken`: the stems with any preset file. `note`: the last thing to tell about presets,
    for the status line."""

    def __init__(self, mapping: Mapping, files: Files):
        self._map, self._files = mapping, files
        self.names: list[str] = []
        self.taken: set[str] = set()
        self.note = ""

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
        changed, skipped = renamePresets(self._files, [*self.names, LIVE], pairs)
        if changed or skipped:
            skips = f"; skipped {', '.join(skipped)}" if skipped else ""
            self.note = f"Renamed {len(pairs)} targets in {len(changed)} presets{skips}"
        return changed

    def _write(self, name: str, stored: dict[str, str]) -> bool:
        """Writes the map rows and the values of their targets as the files of `name` whose text changed; False on an
        `OSError`. A `stored` text that reads as the current value is kept."""
        values = capture(self._map, self._parameters(), stored)
        texts = (cellsText(toCells(self._map.all)), cellsText(valueCells(values)))
        title = "Live state" if name == LIVE else f"Preset {name}"
        return self._attempt(f"{title} not saved", self._files.write, name, texts)

    def _drop(self, removed: tuple[str, Texts], restore: bool) -> None:
        """Deletes both files of a deleted preset, or writes them back (`restore`: an undo); lists the folder."""
        name, texts = removed
        if restore:
            self._attempt(f"Preset {name} not restored", self._files.write, name, texts)
        else:
            self._attempt(f"Preset {name} not deleted", self._files.remove, name)
        self.scan()

    def _parameters(self) -> list[str]:
        """The parameter targets of the map rows."""
        return [row.target for row in self._map.all if not isAction(row.target)]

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
        files = self._files.names()
        self.names, self.taken = listed(files), taken(files)
