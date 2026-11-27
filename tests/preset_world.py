"""A preset host on the ports in memory (`rig.py`): `World` runs the core host without a profile."""
from __future__ import annotations

from midimap.core.memory import MemoryStore
from midimap.core.presets import cellsText, valueCells
from midimap.core.rows import Row, toCells

from .rig import Rig


class World(Rig):
    """A map of `rows` over the owners `noise1` (`Amp` 0.5, `Seed` 1) and `geo1` (`Tx` 0); the preset files in
    `files`."""

    def __init__(self, rows: list[Row]):
        super().__init__(MemoryStore(toCells(rows), Changemarks=True))
        self.noise = self.registry.add("noise1", {"Amp": 0.5, "Seed": 1.0})
        self.geo = self.registry.add("geo1", {"Tx": 0.0})
        self.host.load([], [])
        self.bind()

    @property
    def binds(self) -> int:
        """Binds so far."""
        return len(self.surface.binds)

    def flush(self) -> None:
        self.host.flush()

    def write(self, name: str, rows: list[Row] | None, values: dict[str, str]) -> None:
        mapText = None if rows is None else cellsText(toCells(rows))
        self.files.write(name, (mapText, cellsText(valueCells(values))))

    def text(self, file: str) -> str:
        return self.files.texts[file]

    def listed(self) -> list[str]:
        """The file names, sorted."""
        return sorted(self.files.names())
