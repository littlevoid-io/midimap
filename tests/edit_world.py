"""A map on the ports in memory (`rig.py`): `Desk` runs the core host over the controls of the XL3: the device is started
and answers one frame later. Presets over fixed owners: `preset_world.py`."""
from __future__ import annotations

from midimap.core.memory import MemoryStore
from midimap.core.registry import Parameter
from midimap.core.rows import Row, toCells

from .rig import Rig

# The answer of the XL3 to its start: DAW mode on.
DAW_ON = (0x9F, 12, 127)


class Desk(Rig):
    """A map of `rows` over the operators of `owners` (owner path: par values in dialog order)."""

    def __init__(self, rows: list[Row], **owners: dict[str, float]):
        super().__init__(MemoryStore(toCells(rows), Active=True))
        for path, values in owners.items():
            self.registry.add(path, values)
        self.start()
        self.device.advance(1 / 60)
        self.host.receive(DAW_ON, self.device.now())

    def grow(self, path: str, name: str, value: float = 0.0) -> Parameter:
        """Gives the operator `path` the new par `name`, last in dialog order."""
        owner = next(owner for owner in self.registry.owners if owner.path == path)
        owner.pars[name] = Parameter(owner, name, value)
        return owner.pars[name]

    def targets(self) -> list[tuple[str, str, int | None, str | None]]:
        """Control, target, page and group of every row of the map."""
        return [(row.control, row.target, row.page, row.group) for row in self.map.all]
