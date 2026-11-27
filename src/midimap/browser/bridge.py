"""The browser host (`web/src/host`): the core host on the ports of the worker, driven by the worker runtime
(`web/src/host/worker/runtime.ts`) with JSON texts. Each input (`inputs.py`) returns what it sends: messages to the page
(`FromWorker` of `web/src/host/messages.ts`) and timers for the runtime. In the worker: `Store`, `Files` and `History`
in memory (`core/memory.py`), mirrored to the page store (`mirror.py`); `Targets` and `Owners` as the page describes
them (`targets.py`); `Device` and `Surface` as requests to the page (`device.py`, `surface.py`)."""
from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

from midimap.browser.device import BrowserDevice
from midimap.browser.inputs import HANDLERS
from midimap.browser.mirror import Mirror, restore
from midimap.browser.surface import BrowserSurface
from midimap.browser.targets import BrowserTargets
from midimap.core.host import Host
from midimap.core.memory import MemoryFiles, MemoryHistory, MemoryStore
from midimap.core.ports import Ports
from midimap.core.presets import textCells
from midimap.core.profile import parseProfile
from midimap.devices.catalog import DEVICES, profile

if TYPE_CHECKING:
    from midimap.browser.device import Out
    from midimap.core.profile import Control



class Bridge:
    """Built from the `Config` of the page (`messages.ts`): `device` (a folder of `devices/`; None: the first),
    `relative`, `ports` (in, out; both empty: found by name), `flags`, what the page kept (`stored`), the `params` of
    its adapters and its `active` owner. The first input is `load`. Raises on a device not in `midimap.zip`."""

    def __init__(self, text: str):
        config = json.loads(text)
        self.outbox: list[Out] = []
        self.store = MemoryStore(**config["flags"])
        restore(self.store, config["stored"])
        self.files, self.history = MemoryFiles(config["stored"]["files"]), MemoryHistory()
        self.targets = BrowserTargets()
        self.targets.update(config["params"])
        self.targets.follow(config["active"])
        device = shipped(config["device"])
        inport, outport = config["ports"]
        self.device = BrowserDevice(DEVICES[device], config["relative"], (inport, outport), self.outbox)
        self.surface = BrowserSurface(self.outbox)
        self.host = Host(Ports(self.store, self.targets, self.targets, self.files, self.history, self.device,
                               self.surface))
        self.profile: list[Control] = parseProfile(textCells(profile(device).read_text(encoding="utf-8")))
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


def shipped(device: str | None) -> str:
    """The id of `device` (None: the first device shipped, `DEFAULT` where shipped); raises when its folder is not in
    `midimap.zip`."""
    name = next(iter(DEVICES)) if device is None else device
    if name not in DEVICES:
        raise ValueError(f"device {name!r} is not one of the devices shipped {tuple(DEVICES)} (`midimap({{ devices }})`)")
    return name
