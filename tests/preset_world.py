"""A preset host on the ports in memory (`core/memory.py`, `core/registry.py`): `World` runs the core host
(`core/host.py`) as `MidimapExt` does, without a profile."""
from __future__ import annotations

from midimap.core.holds import Holds
from midimap.core.host import Host
from midimap.core.memory import (
    MemoryDevice,
    MemoryFiles,
    MemoryHistory,
    MemoryStore,
)
from midimap.core.memorysurface import MemorySurface
from midimap.core.ports import Ports
from midimap.core.presets import cellsText, valueCells
from midimap.core.registry import Registry
from midimap.core.rows import Row, toCells
from midimap.drivers.catalog import DRIVERS


class World:
    """A map of `rows` over the owners `noise1` (`Amp` 0.5, `Seed` 1) and `geo1` (`Tx` 0); the preset files in
    `files`."""

    def __init__(self, rows: list[Row]):
        self.history = MemoryHistory()
        self.registry = Registry()
        self.noise = self.registry.add("noise1", {"Amp": 0.5, "Seed": 1.0})
        self.geo = self.registry.add("geo1", {"Tx": 0.0})
        self.store = MemoryStore(toCells(rows), Changemarks=True)
        self.files = MemoryFiles()
        self.surface = MemorySurface()
        self.host = Host(Ports(self.store, self.registry, self.registry, self.files, self.history,
                               MemoryDevice(DRIVERS["lcxl3"]), self.surface))
        self.map, self.presets, self.undo = self.host.map, self.host.presets, self.host.undo
        self.host.load([], [])
        self.bind()

    @property
    def binds(self) -> int:
        """Binds so far."""
        return len(self.surface.binds)

    @property
    def holds(self) -> Holds:
        """The layer holds of the device session."""
        return self.host.session.holds

    def bind(self) -> None:
        self.host.bind()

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
