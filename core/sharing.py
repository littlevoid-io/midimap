"""Another host on the device (`connection.py`), seen through identity requests (`drivers/identity.py`). The device
answers a request to every host on its port, and requests carry no nonce: each host asks every `PERIOD` seconds and
counts its own requests, so an answer it did not ask for, or a request it receives, comes from another host. Times are
the host clock (`Device.now`), as in `connection.py`."""
from __future__ import annotations

from collections.abc import Callable
from functools import partial
from typing import TYPE_CHECKING

from littlelib.midi.mapper.drivers.identity import ANSWERED, REQUEST

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.device import Device

# Seconds between the identity requests of a host while it uses the device.
PERIOD = 2.0
# Seconds within which the device answers a request: a request without an answer by then is no longer counted.
ANSWER = 1.0
# Seconds without a sign of another host after which the note goes, at the next request.
GONE = 5.0
# What the status shows after the device status while another host uses the device.
SHARED = "another host uses the device"


class Sharing:
    """`shared`: another host used the device within `GONE` seconds; `changed` is called when it changes. Asks from
    `start` until `stop`; reports count only in between."""

    def __init__(self, device: Device, changed: Callable[[], None]):
        self._device = device
        self._changed = changed
        self.shared = False
        # Whether the host asks; the times of its requests not answered yet; the time of the last sign of another host.
        self._asking = False
        self._asked: list[float] = []
        self._seen = float("-inf")
        # Starts and stops so far: a request loop of an earlier start ends.
        self._runs = 0

    def start(self) -> None:
        """The host started the device: asks now, then every `PERIOD` seconds."""
        self._runs += 1
        self._asking, self._asked = True, []
        self._ask(self._runs)

    def stop(self) -> None:
        """The host released the device or its ports closed: no requests, no note."""
        self.end()
        self._share(False)

    def end(self) -> None:
        """The host itself goes away (TouchDesigner: its extension is replaced): no requests, nothing shown. A loop
        left running would be another host to the one that follows."""
        self._runs += 1
        self._asking = False

    def report(self, value: int, time: float) -> None:
        """An identity request (`ASKED`) or answer (`ANSWERED`) received at `time`. An answer counts as the one to the
        oldest own request of the last `ANSWER` seconds; any other is a sign of another host."""
        if not self._asking:
            return
        self._asked = [asked for asked in self._asked if time - asked < ANSWER]
        if value == ANSWERED and self._asked:
            del self._asked[0]
            return
        self._seen = time
        self._share(True)

    def _ask(self, run: int) -> None:
        if run != self._runs:
            return
        device = self._device
        now = device.now()
        if now - self._seen > GONE:
            self._share(False)
        self._asked.append(now)
        device.send([REQUEST])
        device.later(PERIOD, partial(self._ask, run))

    def _share(self, shared: bool) -> None:
        if shared != self.shared:
            self.shared = shared
            self._changed()
