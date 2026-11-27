"""A map on the ports in memory (`core/memory.py`, `core/registry.py`): `Desk` runs the core host (`core/host.py`) as
`MapperExt` does, over the controls of the XL3: the device is started and answers one frame later. Presets over fixed owners: `preset_world.py`."""
from __future__ import annotations

from littlelib.midi.mapper.core.holds import Holds
from littlelib.midi.mapper.core.host import Host
from littlelib.midi.mapper.core.memory import (
    MemoryDevice,
    MemoryFiles,
    MemoryHistory,
    MemoryStore,
)
from littlelib.midi.mapper.core.memorysurface import MemorySurface
from littlelib.midi.mapper.core.ports import Ports
from littlelib.midi.mapper.core.registry import Parameter, Registry
from littlelib.midi.mapper.core.rows import Row, toCells
from littlelib.midi.mapper.drivers.catalog import DRIVERS

from .helpers import lcxl3

# The answer of the XL3 to its start: DAW mode on.
DAW_ON = (0x9F, 12, 127)


class Desk:
    """A map of `rows` over the operators of `owners` (owner path: par values in dialog order)."""

    def __init__(self, rows: list[Row], **owners: dict[str, float]):
        self.registry = Registry()
        for path, values in owners.items():
            self.registry.add(path, values)
        self.store = MemoryStore(toCells(rows), Active=True)
        self.files, self.history = MemoryFiles(), MemoryHistory()
        self.device, self.surface = MemoryDevice(DRIVERS["lcxl3"]), MemorySurface()
        self.host = Host(Ports(self.store, self.registry, self.registry, self.files, self.history, self.device,
                               self.surface))
        self.map, self.undo = self.host.map, self.host.undo
        controls = lcxl3()
        self.host.load(controls, controls)
        self.host.connect(restart=False)
        self.device.advance(1 / 60)
        self.host.receive(DAW_ON, self.device.now())

    @property
    def holds(self) -> Holds:
        """The layer holds of the device session."""
        return self.host.session.holds

    def bind(self) -> None:
        self.host.bind()

    def grow(self, path: str, name: str, value: float = 0.0) -> Parameter:
        """Gives the operator `path` the new par `name`, last in dialog order."""
        owner = next(owner for owner in self.registry.owners if owner.path == path)
        owner.pars[name] = Parameter(owner, name, value)
        return owner.pars[name]

    def targets(self) -> list[tuple[str, str, int | None, str | None]]:
        """Control, target, page and group of every row of the map."""
        return [(row.control, row.target, row.page, row.group) for row in self.map.all]
