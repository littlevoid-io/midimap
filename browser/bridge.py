"""The browser host (`web/src/host`): the core host on the ports of the worker, driven by the worker runtime
(`web/src/host/worker/runtime.ts`) with JSON texts. Each input (`inputs.py`) returns what it sends: messages to the page
(`FromWorker` of `web/src/host/messages.ts`) and timers for the runtime. In the worker: `Store`, `Files` and `History`
in memory (`core/memory.py`), mirrored to the page store (`mirror.py`); `Targets` and `Owners` as the page describes
them (`targets.py`); `Device` and `Surface` as requests to the page (`device.py`, `surface.py`)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING, Any

from littlelib.midi.mapper.browser.device import BrowserDevice
from littlelib.midi.mapper.browser.inputs import HANDLERS
from littlelib.midi.mapper.browser.mirror import Mirror, restore
from littlelib.midi.mapper.browser.surface import BrowserSurface
from littlelib.midi.mapper.browser.targets import BrowserTargets
from littlelib.midi.mapper.core.host import Host
from littlelib.midi.mapper.core.memory import MemoryFiles, MemoryHistory, MemoryStore
from littlelib.midi.mapper.core.ports import Ports
from littlelib.midi.mapper.core.presets import textCells
from littlelib.midi.mapper.core.profile import parseProfile
from littlelib.midi.mapper.drivers.catalog import DRIVERS

if TYPE_CHECKING:
    from littlelib.midi.mapper.browser.device import Out
    from littlelib.midi.mapper.core.profile import Control

PROFILES = Path(__file__).parents[1] / "profiles"


class Bridge:
    """Built from the `Config` of the page (`messages.ts`): `driver` (its profile is `profiles/<driver>.tsv`),
    `relative`, `ports` (in, out; both empty: found by name), `flags`, what the page kept (`stored`), the `params` of
    its adapters and its `active` owner. The first input is `load`."""

    def __init__(self, text: str):
        config = json.loads(text)
        self.outbox: list[Out] = []
        self.store = MemoryStore(**config["flags"])
        restore(self.store, config["stored"])
        self.files, self.history = MemoryFiles(config["stored"]["files"]), MemoryHistory()
        self.targets = BrowserTargets()
        self.targets.update(config["params"])
        self.targets.follow(config["active"])
        inport, outport = config["ports"]
        self.device = BrowserDevice(DRIVERS[config["driver"]], config["relative"], (inport, outport), self.outbox)
        self.surface = BrowserSurface(self.outbox)
        self.host = Host(Ports(self.store, self.targets, self.targets, self.files, self.history, self.device,
                               self.surface))
        profile = (PROFILES / f"{config['driver']}.tsv").read_text(encoding="utf-8")
        self.profile: list[Control] = parseProfile(textCells(profile))
        self.mirror = Mirror(self.store, self.files, config["stored"])
        self._steps: tuple[str | None, str | None] = (None, None)

    def handle(self, text: str) -> str:
        """One input, `{kind, now, ...}` (`now`: the clock of the runtime, seconds); returns the outputs."""
        message: dict[str, Any] = json.loads(text)
        self.device.time = message["now"]
        HANDLERS[message["kind"]](self, message)
        self._settle()
        outputs = list(self.outbox)
        self.outbox.clear()
        return json.dumps(outputs)

    def _settle(self) -> None:
        """The values written, the owners opened (`Owners.open`), what the page keeps and the undo steps, where they
        changed."""
        written = self.targets.taken()
        if written:
            self.outbox.append({"kind": "write", "values": written})
        if self.targets.opened:
            self.outbox.append({"kind": "reveal", "owners": [owner.path for owner in self.targets.opened]})
            self.targets.opened.clear()
        stored = self.mirror.changes()
        if stored is not None:
            self.outbox.append(stored)
        steps = self.history.steps, self.history.undone
        names = (steps[0][-1][0] if steps[0] else None, steps[1][-1][0] if steps[1] else None)
        if names != self._steps:
            self._steps = names
            self.outbox.append({"kind": "history", "undo": names[0], "redo": names[1]})
