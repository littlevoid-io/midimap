"""Spike host without TouchDesigner: the core host (`core/host.py`) on the ports in memory, with the Launch Control XL 3
driver and a generated map. `receive` takes one device message (as `Binder.Receive`); `flush` returns the feedback bytes
of what changed (as `Binder.Flush`, once per animation frame). Targets are pars in memory (`core/registry.py`)."""
from __future__ import annotations

import gc
import time
from pathlib import Path

import littlelib.midi.mapper.core.host as core
import littlelib.midi.mapper.drivers.lcxl3 as lcxl3
from littlelib.midi.mapper.core.defaults import defaults
from littlelib.midi.mapper.core.events import Input
from littlelib.midi.mapper.core.memory import (
    MemoryDevice,
    MemoryFiles,
    MemoryHistory,
    MemoryStore,
    MemorySurface,
)
from littlelib.midi.mapper.core.params import Param
from littlelib.midi.mapper.core.ports import Ports
from littlelib.midi.mapper.core.presets import textCells
from littlelib.midi.mapper.core.profile import Control, bindable, parseProfile
from littlelib.midi.mapper.core.registry import Registry
from littlelib.midi.mapper.core.rows import Row, toCells

PROFILE = Path(__file__).parent / "littlelib/midi/mapper/profiles/lcxl3.tsv"
# One color per row of the device, as groups of a map would have.
COLORS = ("ff0000", "00ff00", "8000ff", "ffaa00")
# The operator of each target: `spike/<control>`, with the par `Value`.
VALUE = "Value"


def owner(control: Control) -> str:
    return f"spike/{control.name}"


def target(control: Control) -> str:
    return f"{owner(control)}:{VALUE}"


def registry(controls: list[Control]) -> Registry:
    """One operator per control with one par: a toggle per button, else a float over 0..1."""
    found = Registry()
    for control in controls:
        par = found.add(owner(control), {VALUE: 0.0}).pars[VALUE]
        par.shape = Param("", "", "toggle" if control.kind == "button" else "float")
    return found


def rows(controls: list[Control]) -> list[Row]:
    """The default bindings of the profile (page and layer actions), every other control bound to its parameter."""
    own = defaults(controls)
    taken = {row.control for row in own}
    free = [control for control in controls if control.name not in taken]
    return own + [Row(control.name, target(control), color=COLORS[control.row % len(COLORS)]) for control in free]


def flat(messages: list[tuple[int, ...]]) -> list[int]:
    return [byte for message in messages for byte in message]


class Host:
    def __init__(self):
        profile = parseProfile(textCells(PROFILE.read_text()))
        controls = bindable(profile)
        self.registry = registry(controls)
        self.device = MemoryDevice(lcxl3)
        ports = Ports(MemoryStore(toCells(rows(controls))), self.registry, self.registry, MemoryFiles(),
                      MemoryHistory(), self.device, MemorySurface())
        self.core = core.Host(ports)
        self.core.map.load(controls)
        self.core.take(profile, controls)
        self.core.bind()
        self.device.sent.clear()
        self.core.forget()
        # The values at the last `changes`, Python GC pauses in ms.
        self._seen = self._values()
        self._pauses: list[float] = []
        self._collecting = 0.0
        gc.callbacks.append(self._collected)

    def start(self) -> list[int]:
        """The bytes that put the device in DAW mode with absolute encoders."""
        return flat(lcxl3.start(self.core.controls))

    def receive(self, *message: int) -> None:
        event = self.core.decode(message)
        if isinstance(event, Input):
            self.core.input(event)

    def flush(self) -> list[int]:
        """The feedback bytes of the states, encoder positions and title that changed since the last flush."""
        self.core.flush()
        sent, self.device.sent = self.device.sent, []
        return flat(sent)

    def forget(self) -> None:
        """The next flush sends every state and the title again (`Host.forget`)."""
        self.core.forget()

    def changes(self) -> dict[str, float]:
        """The targets written since the last call, with their values."""
        values = self._values()
        changed = {name: value for name, value in values.items() if self._seen.get(name) != value}
        self._seen = values
        return changed

    def pauses(self) -> list[float]:
        """The Python GC pauses in ms since the last call."""
        pauses, self._pauses = self._pauses, []
        return pauses

    def _values(self) -> dict[str, float]:
        pars = [par for owner in self.registry.owners for par in owner.pars.values()]
        return {name: par.value for name, par in zip(self.registry.names(pars), pars, strict=True) if name}

    def _collected(self, phase: str, _info: dict[str, int]) -> None:
        if phase == "start":
            self._collecting = time.perf_counter()
        else:
            self._pauses.append((time.perf_counter() - self._collecting) * 1000)
