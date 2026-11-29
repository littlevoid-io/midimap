"""The browser host (`web/src/host`): the core host on the ports of the worker, driven by the worker runtime
(`web/src/host/worker/runtime.ts`) with JSON texts. Each input (`inputs.py`) returns what it sends: messages to the page
(`FromWorker` of `web/src/host/messages.ts`) and timers for the runtime. In the worker: `Store`, `Files` and `History`
in memory (`core/memory.py`), mirrored to the page store (`mirror.py`); `Targets` and `Owners` as the page describes
them (`targets.py`); `Device` and `Surface` as requests to the page (`device.py`, `surface.py`); the device in use
from the catalog (`devices.py`)."""
from __future__ import annotations

import json
from functools import partial
from typing import TYPE_CHECKING, Any

from midimap.browser.device import BrowserDevice
from midimap.browser.devices import PROJECT, Devices
from midimap.browser.inputs import HANDLERS
from midimap.browser.mirror import Mirror, restore
from midimap.browser.surface import BrowserSurface
from midimap.browser.targets import BrowserTargets
from midimap.core.host import Host
from midimap.core.memory import MemoryFiles, MemoryHistory, MemoryStore
from midimap.core.ports import Ports
from midimap.core.profile import bindable
from midimap.devices.catalog import DRIVERS, GENERIC

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from midimap.browser.device import Out
    from midimap.browser.inputs import Message

# The input that answers a scan: it passes while the others are held for the automatic device.
SCANNED = "scanned"


class Bridge:
    """Built from the `Config` of the page (`messages.ts`): `device` (`auto`, or a device of `midimap.zip` or of the
    app's device folders in `project`), `relative`, `ports` (in, out; both empty: found by name), `flags`, what the
    page kept (`stored`), the `params` of its adapters and its `active` owner. The first input is `load`. Raises on a
    device not in the menu. `auto`: the device is chosen at the answer of a scan; the inputs until then are `held`,
    then handled in order."""

    def __init__(self, text: str, project: Path = PROJECT):
        config = json.loads(text)
        self.outbox: list[Out] = []
        self.store = MemoryStore(**config["flags"])
        restore(self.store, config["stored"])
        self.files, self.history = MemoryFiles(config["stored"]["files"]), MemoryHistory()
        self.targets = BrowserTargets()
        self.targets.update(config["params"])
        self.targets.follow(config["active"])
        inport, outport = config["ports"]
        self.device = BrowserDevice(DRIVERS[GENERIC], config["relative"], (inport, outport), self.outbox, self._seek)
        self.devices = Devices(config["device"], project, self.device)
        self.surface = BrowserSurface(self.outbox)
        self.host = Host(Ports(self.store, self.targets, self.targets, self.files, self.history, self.device,
                               self.surface))
        self.host.connection.remark(self.devices.errors())
        self.mirror = Mirror(self.store, self.files, config["stored"])
        self.held: list[Message] | None = None
        self._steps: tuple[str | None, str | None] = (None, None)

    def handle(self, text: str) -> str:
        """One input, `{kind, now, ...}` (`now`: the clock of the runtime, seconds); returns the outputs."""
        message: dict[str, Any] = json.loads(text)
        self.device.time = message["now"]
        if self.held is not None and message["kind"] != SCANNED:
            self.held.append(message)
        else:
            HANDLERS[message["kind"]](self, message)
        self._settle()
        outputs = list(self.outbox)
        self.outbox.clear()
        return json.dumps(outputs)

    def load(self) -> None:
        """The first input: the start on the device of the config. `auto`: the page lists its ports first; the inputs
        wait for the device (`_chosen`)."""
        if not self.devices.automatic:
            self._start()
            return
        self.held = []
        self.device.scan(self._chosen)

    def _chosen(self, inputs: list[str], outputs: list[str]) -> None:
        self.devices.choose(inputs, outputs)
        held, self.held = self.held or [], None
        self._start()
        for message in held:
            HANDLERS[message["kind"]](self, message)

    def _start(self) -> None:
        """The start (`MidimapExt.Load`, `StartPresets`): the device and the presets."""
        if self._loaded():
            self.host.presets.start()

    def _loaded(self) -> bool:
        """The profile of the device in use and the map made current, the device started (`MidimapExt.Load` with a
        restart). An invalid map shows as the status and starts nothing: False."""
        host, profile = self.host, self.devices.profile
        try:
            host.load(profile, bindable(profile))
        except ValueError as error:
            host.connection.note(str(error))
            return False
        host.connect(True)
        return True

    def reconnect(self) -> None:
        """A device was connected or disconnected: once the changes settled the device starts again
        (`Connection.reconnect`); `auto` chooses again first, as `MidimapExt.Reconnect`."""
        start = self.host.start
        self.host.connection.reconnect(partial(self._rescan, start) if self.devices.automatic else start)

    def _seek(self) -> None:
        """`auto` found no device (`Device.seek`): chosen again; still none: the next retry follows."""
        self._rescan(self.host.connection.retry.failed)

    def _rescan(self, unchanged: Callable[[], None]) -> None:
        self.device.scan(partial(self._rescanned, unchanged))

    def _rescanned(self, unchanged: Callable[[], None], inputs: list[str], outputs: list[str]) -> None:
        """Another device: its profile loads and it starts; the same: `unchanged`."""
        if self.devices.choose(inputs, outputs):
            self._loaded()
        else:
            unchanged()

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
