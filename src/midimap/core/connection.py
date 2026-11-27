"""The life of the device on its port (`device.py`): start, readiness, reconnect and the status text; the ports of a
start: `detection.py`. Time is the host clock in seconds (`Device.now`): each report carries the time it was received,
delays are requests to the host (`Device.later`). This file is the one place of that time model."""
from __future__ import annotations

from collections.abc import Callable
from functools import partial
from typing import TYPE_CHECKING

from midimap.core.detection import Detection
from midimap.core.sharing import SHARED, Sharing
from midimap.drivers.identity import IDENTITY

if TYPE_CHECKING:
    from midimap.core.device import Device
    from midimap.core.profile import Control
    from midimap.core.storage import Store
    from midimap.drivers.midi import Report

# Seconds without another device change before the ports open again: a device that is plugged in changes several times.
SETTLE = 0.5
# The status once every pair found was tried and none answered (`detection.py`).
NO_ANSWER = "no answer from the device"


class Connection:
    """`ready`: feedback reaches the device and its input counts. `status`: the text shown (`Device.show`): a note of
    the host in place of the device status while it lasts, then a remark of the host, then `SHARED` while another
    host uses the device (`sharing`). `changed` is called when the status changes."""

    def __init__(self, device: Device, store: Store, changed: Callable[[], None]):
        self._device = device
        self._store = store
        self._changed = changed
        self.ready = False
        self.status = ""
        self.sharing = Sharing(device, self._update)
        self.detection = Detection(device, self._begin, self._failed)
        # The status of the device, shown again after a note; the note of the host, until the next device status; its
        # remark, until the next; the time of the last start; device changes so far.
        self._state = self._note = self._remark = ""
        self._started = float("-inf")
        self._changes = 0
        # The controls of the start, and what it calls after the first pair opened.
        self._controls: list[Control] = []
        self._done: Callable[[], None] | None = None

    def start(self, controls: list[Control], done: Callable[[], None]) -> None:
        """Opens the ports (`Detection`), then starts or releases the device (`Active`) on each pair opened, and calls
        `done` after the first. It is ready once it answered; a driver without a handshake is ready at once. A port
        that does not open, or no pair found: `device not connected`; no found pair answered: `NO_ANSWER`."""
        self._controls, self._done = controls, done
        self.detection.start()

    def _begin(self, connected: bool) -> None:
        device, driver = self._device, self._device.current()
        self.ready, self._started = False, device.now()
        self.sharing.stop()
        if not self._store.flag("Active"):
            device.send(driver.stop())
            self._show("off")
        elif connected:
            self._send()
        else:
            self._show("device not connected")
            self.detection.wait()
        done, self._done = self._done, None
        if done is not None:
            done()

    def _send(self) -> None:
        """Sends the start; a found pair waits for the answer (`Detection.wait`)."""
        device, driver = self._device, self._device.current()
        device.send(driver.start(self._controls, device.relative()))
        if driver.IDENTIFY:
            self.sharing.start()
        self.ready = not driver.HANDSHAKE
        self._show("waiting for the device" if driver.HANDSHAKE else "ready")
        self.detection.wait()

    def _failed(self) -> None:
        """No found pair answered the start: the ports are closed."""
        self.sharing.stop()
        self._show(NO_ANSWER)

    def report(self, report: Report, time: float) -> bool:
        """Applies a device report received at `time`; True when readiness changed. `identity`: to `sharing`; any
        other: ready as the driver says (`Driver.ready`). Reports received up to the time of the start are leftovers
        of an earlier session."""
        if time <= self._started:
            return False
        if report.name == IDENTITY:
            self.sharing.report(report.value, time)
            return False
        ready = self._device.current().ready(report)
        if ready == self.ready:
            return False
        self.ready = ready
        if ready:
            self.detection.keep()
        self._show("ready" if ready else "device left host mode")
        return True

    def reconnect(self, reopen: Callable[[], None]) -> None:
        """A device was connected or disconnected: closes the ports and calls `reopen` `SETTLE` seconds after the
        last change."""
        self.ready = False
        self.sharing.stop()
        self.detection.stop()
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

    def remark(self, text: str) -> None:
        """Shows `text` of the host (device folders left out) after the status until the next remark; empty: none."""
        self._remark = text
        self._update()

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
        """Shows the note or the device status, the remark, and `SHARED` while another host uses the device; True when
        the text changed."""
        shared = SHARED if self.sharing.shared else ""
        text = ", ".join(part for part in (self._note or self._state, self._remark, shared) if part)
        changed = text != self.status
        self.status = text
        self._device.show(text)
        return changed
