"""The life of the device on its port (`device.py`): start, readiness, reconnect and the status text. Time is the host
clock in seconds (`Device.now`): each report carries the time it was received, delays are requests to the host
(`Device.later`). This file is the one place of that time model."""
from __future__ import annotations

from collections.abc import Callable
from functools import partial
from typing import TYPE_CHECKING

from littlelib.midi.mapper.core.sharing import SHARED, Sharing
from littlelib.midi.mapper.drivers.identity import IDENTITY

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.device import Device
    from littlelib.midi.mapper.core.profile import Control
    from littlelib.midi.mapper.core.storage import Store
    from littlelib.midi.mapper.drivers.generic import Report

# Device modes in which the host owns the controls (XL3: DAW Mixer, DAW Control).
HOST_MODES = (1, 2)
# Seconds without another device change before the ports open again: a device that is plugged in changes several times.
SETTLE = 0.5


class Connection:
    """`ready`: feedback reaches the device and its input counts. `status`: the text shown (`Device.show`): a note of
    the host in place of the device status while it lasts, then `SHARED` while another host uses the device
    (`sharing`). `changed` is called when the status changes."""

    def __init__(self, device: Device, store: Store, changed: Callable[[], None]):
        self._device = device
        self._store = store
        self._changed = changed
        self.ready = False
        self.status = ""
        self.sharing = Sharing(device, self._update)
        # The status of the device, shown again after a note; the note of the host, until the next device status;
        # the time of the last start; device changes so far.
        self._state = self._note = ""
        self._started = float("-inf")
        self._changes = 0

    def start(self, controls: list[Control], done: Callable[[], None]) -> None:
        """Opens the ports, then starts or releases the device (`Active`) and calls `done`. It is ready once it
        answered; a driver without a handshake is ready at once. A port that does not open: `device not connected`."""
        self._device.open(partial(self._begin, controls, done))

    def _begin(self, controls: list[Control], done: Callable[[], None], connected: bool) -> None:
        device, driver = self._device, self._device.current()
        self.ready, self._started = False, device.now()
        self.sharing.stop()
        if not self._store.flag("Active"):
            device.send(driver.stop())
            self._show("off")
        elif not connected:
            self._show("device not connected")
        else:
            device.send(driver.start(controls, device.relative()))
            if driver.IDENTIFY:
                self.sharing.start()
            self.ready = not driver.HANDSHAKE
            self._show("waiting for the device" if driver.HANDSHAKE else "ready")
        done()

    def report(self, report: Report, time: float) -> bool:
        """Applies a device report received at `time`; True when readiness changed. `daw`, `ready`: the answer to the
        start. `mode`: the device entered or left its host modes. `identity`: to `sharing`. Reports received up to the
        time of the start are leftovers of an earlier session."""
        if time <= self._started:
            return False
        if report.name == IDENTITY:
            self.sharing.report(report.value, time)
            return False
        ready = report.value in HOST_MODES if report.name == "mode" else bool(report.value)
        if ready == self.ready:
            return False
        self.ready = ready
        self._show("ready" if ready else "device left host mode")
        return True

    def reconnect(self, reopen: Callable[[], None]) -> None:
        """A device was connected or disconnected: closes the ports and calls `reopen` `SETTLE` seconds after the
        last change."""
        self.ready = False
        self.sharing.stop()
        self._device.close()
        self._changes += 1
        self._show("reconnecting")
        self._device.later(SETTLE, partial(self._reopen, self._changes, reopen))

    def _reopen(self, change: int, reopen: Callable[[], None]) -> None:
        if change == self._changes:
            reopen()

    def note(self, text: str) -> None:
        """Shows `text` of the host (an invalid table) in place of the device status."""
        self._note = text
        self._render()
        self._changed()

    def clear(self) -> None:
        """Shows the device status again, in place of a note."""
        self._show(self._state)

    def _show(self, text: str) -> None:
        self._state, self._note = text, ""
        self._update()

    def _update(self) -> None:
        if self._render():
            self._changed()

    def _render(self) -> bool:
        """Shows the note or the device status, with `SHARED` after it while another host uses the device; True when
        the text changed."""
        text = self._note or self._state
        text = f"{text}, {SHARED}" if self.sharing.shared else text
        changed = text != self.status
        self.status = text
        self._device.show(text)
        return changed
