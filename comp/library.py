"""The current preset of the `surface` COMP (`docs/presets.md`) with its files in memory, and the file actions new,
duplicate, save and rename. The folder: `folder.py`; recall, reset and delete: `presets.py`."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from littlelib.midi.surface.comp.files import (
    movePreset,
    parsedPreset,
    readPreset,
    writePreset,
)
from littlelib.midi.surface.comp.folder import Folder
from littlelib.midi.surface.comp.marks import Marks
from littlelib.midi.surface.core.names import LIVE, copyName, freeName, nameNote
from littlelib.utils.params.params import setIfChanged

if TYPE_CHECKING:
    from littlelib.midi.surface.comp.mapping import Mapping
    from littlelib.midi.surface.core.rows import Row

# The preset fields of the `state` message: `presets`, `preset`, `differs`, `note`.
Shown = tuple[tuple[str, ...], str, bool, str]


class Library(Folder):
    """The current preset is the par `Preset`; empty, or a name without both files in the folder: the live state. The
    current preset's files are read into memory at start, recall, new and save; `marks` compares the surface with
    them. The files of the live state (stem `LIVE`) are written when the surface leaves it and on a project save."""

    def __init__(self, ownerComp: COMP, mapping: Mapping, flush: Callable[[], None]):
        super().__init__(ownerComp, mapping)
        self._flush = flush
        self.marks = Marks(ownerComp, mapping)
        self.current = ""
        self._values: dict[str, str] = {}
        # The preset fields of the last `state` message (`view/presets.py`); None before the first.
        self.sent: Shown | None = None

    def shown(self) -> Shown:
        """The preset fields of the `state` message: the named presets, the current one, whether the surface differs
        from it, and the note."""
        return tuple(self.names), self.current, self.marks.differs, self.note

    def unsent(self) -> bool:
        """True when the preset fields changed since the last `state` message, e.g. by a device action."""
        return self.shown() != self.sent

    def create(self) -> None:
        """Saves the surface as the first free `preset01`, `preset02`, ... (`freeName`), which becomes current. From
        the live state its files are written first."""
        self.scan()
        self.note = ""
        if not self.current:
            self._write(LIVE, {})
        self._keep(freeName(self.taken), {})

    def duplicate(self, name: str) -> None:
        """Copies both files of the preset `name` under its next free number (`copyName`); the current preset stays.
        Of the live state (`name` empty): `create`."""
        if not name:
            self.create()
            return
        self.scan()
        if name not in self.names:
            self.note = f"No preset {name}"
            return
        folder, self.note = self.path(), ""
        self._attempt(f"Preset {name} not copied", writePreset, folder, copyName(name, self.taken),
                      readPreset(folder, name))
        self.scan()

    def save(self) -> None:
        """Writes the surface into the files of the current preset."""
        if self.current:
            self.note = ""
            self._keep(self.current, self._values)

    def saveProject(self) -> None:
        """A project save (`SurfaceExt.Save`): the files of the current preset, or of the live state, where their text
        changed. An `OSError` goes to the note."""
        if self.current:
            self.save()
        else:
            self.keepLive()

    def nameNote(self, name: str) -> str:
        """Why the current preset cannot be renamed to `name`; empty when it can."""
        return nameNote(name, [other for other in self.taken if other != self.current])

    def rename(self, name: str) -> None:
        """Renames both files of the current preset; it stays current under `name`. A refused name goes to `note`."""
        if not self.current:
            return
        self.note = self.nameNote(name)
        if not self.note and self._attempt(f"Preset {self.current} not renamed", movePreset, self.path(), self.current,
                                           name):
            self._choose(name)

    def _keep(self, name: str, stored: dict[str, str]) -> None:
        """`_write` of the preset `name`, which becomes current."""
        if self._write(name, stored):
            self._choose(name)

    def _load(self, name: str) -> None:
        """Lists the folder; `name` becomes current with its files in memory (a name without both files: the live state).
        An invalid file is left out, with a note."""
        self.scan()
        self.current = name if name in self.names else ""
        rows: list[Row] | None = None
        self._values = {}
        if self.current:
            try:
                rows, self._values = parsedPreset(self.path(), name)
            except (OSError, ValueError) as error:
                self.note = f"Preset {name}: {error}"
        self.marks.set(self.current, rows, self._values)

    def _choose(self, name: str) -> None:
        """`_load`; `Preset` shows the current preset, the state table its marks."""
        self._load(name)
        setIfChanged(self._comp.par.Preset, "val", self.current)
        self._flush()
