"""The life of the device on its port (`device.py`): start, readiness, reconnect and the status text (`status.py`); the
ports of a start: `detection.py`; starts again after a failed one: `retry.py`. Time is the host clock in seconds
(`Device.now`): each report carries the time it was received, delays are requests to the host (`Device.later`). This
file is the one place of that time model."""
from __future__ import annotations

from collections.abc import Callable
from functools import partial
from typing import TYPE_CHECKING

from midimap.core.detection import Detection
from midimap.core.retry import Retry
from midimap.core.sharing import Sharing
from midimap.core.status import Status
from midimap.drivers.identity import IDENTITY

if TYPE_CHECKING:
    from midimap.core.device import Device
    from midimap.core.profile import Control
    from midimap.core.storage import Store
    from midimap.drivers.midi import Report

# Seconds without another device change before the ports open again: a device that is plugged in changes several times.
SETTLE = 0.5
# The status once no pair was found or a port did not open, and once every pair found was tried and none answered
# (`detection.py`): the starts that failed.
NOT_CONNECTED = "device not connected"
NO_ANSWER = "no answer from the device"
FAILED = (NOT_CONNECTED, NO_ANSWER)


class Connection(Status):
    """`ready`: feedback reaches the device and its input counts. `status`: the text shown (`Status`); `changed` is
    called when it changes. A failed start is tried again (`retry`), its status kept until the device is ready."""

    def __init__(self, device: Device, store: Store, changed: Callable[[], None]):
        super().__init__(device, changed)
        self._store = store
        self.ready = False
        self.sharing = Sharing(device, self._update)
        self.detection = Detection(device, self._begin, self._failed)
        self.retry = Retry(device, store, self._again)
        # The time of the last start; device changes so far.
        self._started = float("-inf")
        self._changes = 0
        # The controls of the start, what it calls after the first pair opened, and what each start calls.
        self._controls: list[Control] = []
        self._done: Callable[[], None] | None = None
        self._bind: Callable[[], None] | None = None

    def start(self, controls: list[Control], done: Callable[[], None]) -> None:
        """Opens the ports (`Detection`), then starts or releases the device (`Active`) on each pair opened, and calls
        `done` after the first. It is ready once it answered; a driver without a handshake is ready at once. A port
        not open, no pair or no device found (`_missing`): `NOT_CONNECTED`; no found pair answered: `NO_ANSWER`."""
        self._controls, self._done, self._bind = controls, done, done
        self.retry.reset()
        self.detection.start()

    def _again(self) -> None:
        """A start again (`Retry`): as `start`; `done` once a pair opened. No device found: the host chooses again
        (`Device.seek`)."""
        if self._missing():
            self._device.seek()
            return
        self._done = self._bind
        self.detection.start()

    def _missing(self) -> bool:
        """The automatic choice found no device (`Device.missing`) and no port is set by hand: the start failed."""
        return self._device.missing() and not any(self._device.chosen())

    def _begin(self, connected: bool) -> None:
        device, driver = self._device, self._device.current()
        self.ready, self._started = False, device.now()
        self.sharing.stop()
        if not self._store.flag("Active"):
            device.send(driver.stop())
            self._show("off")
        elif connected and not self._missing():
            self._send()
        else:
            self._show(NOT_CONNECTED)
            if not self.detection.wait():
                self.retry.failed()
        done = self._done
        if done is not None and (connected or not self.retry.running):
            self._done = None
            done()

    def _send(self) -> None:
        """Sends the start; a found pair waits for the answer (`Detection.wait`). A start again keeps the status until
        the device is ready."""
        device, driver = self._device, self._device.current()
        device.send(driver.start(self._controls, device.relative()))
        if driver.IDENTIFY:
            self.sharing.start()
        self.ready = not driver.HANDSHAKE
        if self.ready:
            self.retry.reset()
        if self.ready or not self.retry.running:
            self._show("ready" if self.ready else "waiting for the device")
        self.detection.wait()

    def _failed(self) -> None:
        """No found pair answered the start: the ports are closed."""
        self.sharing.stop()
        self._show(NO_ANSWER)
        self.retry.failed()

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
            self.retry.reset()
        self._show("ready" if ready else "device left host mode")
        return True

    def reconnect(self, reopen: Callable[[], None]) -> None:
        """A device was connected or disconnected: closes the ports and calls `reopen` `SETTLE` seconds after the
        last change."""
        self.ready = False
        self.sharing.stop()
        self.detection.stop()
        self.retry.reset()
        self._device.close()
        self._changes += 1
        self._show("reconnecting")
        self._device.later(SETTLE, partial(self._reopen, self._changes, reopen))

    def _reopen(self, change: int, reopen: Callable[[], None]) -> None:
        if change == self._changes:
            reopen()

    def toggled(self) -> None:
        """`Autoreconnect` changed: the start again pending does nothing; on, a failed start is tried again from the first
        delay."""
        self.retry.reset()
        if self._state in FAILED:
            self.retry.failed()
