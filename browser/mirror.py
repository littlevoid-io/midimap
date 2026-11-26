"""What the page keeps of the browser host (`Stored` of `web/src/host/store.ts`): the map as the tsv text TouchDesigner
writes to `Mapfile`, the preset files by file name and the fields of `FIELDS`. The host in the worker holds the truth
while it runs; the page store is its mirror, written only from `Mirror.changes`, and read once at start."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

from littlelib.midi.mapper.core.presets import cellsText, textCells

if TYPE_CHECKING:
    from littlelib.midi.mapper.browser.device import Out
    from littlelib.midi.mapper.core.memory import MemoryFiles, MemoryStore

# The fields of the store the page keeps: what TouchDesigner saves with its pars.
FIELDS = ("page", "layer", "preset", "mode")
# What the page keeps: `map` (tsv text; empty: a new map), `files` (text by file name), `fields` (by name of `FIELDS`).
Stored = dict[str, Any]


def restore(store: MemoryStore, stored: Stored) -> None:
    """Fills `store` with what the page kept."""
    store.fill(textCells(stored["map"]))
    for field in FIELDS:
        setattr(store, field, stored["fields"][field])


class Mirror:
    """`changes` returns what changed of `store` and `files` since the last call (at first: since `stored`)."""

    def __init__(self, store: MemoryStore, files: MemoryFiles, stored: Stored):
        self._store, self._files = store, files
        self._table = store.table
        self._map: str = stored["map"]
        self._texts: dict[str, str] = dict(stored["files"])
        self._fields: dict[str, Any] = dict(stored["fields"])

    def changes(self) -> Out | None:
        """A `stored` message with the map text, the files that changed (None: removed) and the fields; None without
        a change. The map is compared only once the store holds another table."""
        found: Out = {}
        if self._store.table is not self._table:
            self._table = self._store.table
            text = cellsText(self._table)
            if text != self._map:
                found["map"] = self._map = text
        texts = self._files.texts
        if texts != self._texts:
            names = texts.keys() | self._texts.keys()
            found["files"] = {name: texts.get(name) for name in sorted(names) if texts.get(name) != self._texts.get(name)}
            self._texts = dict(texts)
        fields = {field: getattr(self._store, field) for field in FIELDS}
        if fields != self._fields:
            found["fields"] = self._fields = fields
        return {"kind": "stored", **found} if found else None
