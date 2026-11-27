"""The one test rig of the core host (`core/host.py`): the host on the ports in memory (`core/memory.py`,
`core/registry.py`), as `MidimapExt` runs it. `Desk` (`edit_world.py`), `World` (`preset_world.py`) and the starts of
`test_detection.py` and `test_generic_device.py` build on it."""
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
from midimap.core.profile import Control, bindable
from midimap.core.registry import Registry
from midimap.devices.catalog import DRIVERS

from .helpers import lcxl3


class Rig:
    """The host on `store` and `device` (default: the XL3 on the ports `in`, `out`); the owners in `registry`."""

    def __init__(self, store: MemoryStore, device: MemoryDevice | None = None):
        self.store, self.registry = store, Registry()
        self.files, self.history, self.surface = MemoryFiles(), MemoryHistory(), MemorySurface()
        self.device = device or MemoryDevice(DRIVERS["lcxl3"])
        self.host = Host(Ports(self.store, self.registry, self.registry, self.files, self.history, self.device,
                               self.surface))
        self.map, self.presets, self.undo = self.host.map, self.host.presets, self.host.undo

    @property
    def holds(self) -> Holds:
        """The layer holds of the device session."""
        return self.host.session.holds

    def bind(self) -> None:
        self.host.bind()

    def start(self, profile: list[Control] | None = None) -> Host:
        """Loads `profile` (default: the XL3 profile) and starts the device; returns the host."""
        profile = lcxl3() if profile is None else profile
        self.host.load(profile, bindable(profile))
        self.host.connect(restart=False)
        return self.host
