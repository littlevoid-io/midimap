"""The device port of the browser host (`core/device.py`). Web MIDI lives on the page: each request is a message of the
outbox, answered by an input of the bridge (`inputs.py`): the ports opened, a timer due. The clock is the time of the
input being handled, in seconds since the epoch, as the page stamps MIDI input (`web/src/host/midi.ts`)."""
from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.device import Driver
    from littlelib.midi.mapper.drivers.settings import Message

# A message to the page (`FromWorker` of `web/src/host/messages.ts`), or a timer for the worker runtime (`later`).
Out = dict[str, Any]


class BrowserDevice:
    """`Device` on `driver`; `ticks`: relative encoders. `time` is set by the bridge for each input. `connected`: the
    page opened the ports at the last answer; messages are sent only then."""

    def __init__(self, driver: Driver, ticks: bool, outbox: list[Out]):
        self.driver, self.ticks, self._outbox = driver, ticks, outbox
        self.time = 0.0
        self.status = ""
        self.connected = False
        # The open request waiting for its answer, with its `then`; requests and timers count up from 1.
        self._opening: tuple[int, Callable[[bool], None]] | None = None
        self._count = 0
        self._timers: dict[int, Callable[[], None]] = {}

    def current(self) -> Driver:
        return self.driver

    def relative(self) -> bool:
        return self.ticks

    def floors(self) -> Mapping[str, float]:
        return self.driver.SUPPORT.floors

    def send(self, messages: list[Message]) -> None:
        if self.connected and messages:
            self._outbox.append({"kind": "device", "messages": [list(message) for message in messages]})

    def open(self, then: Callable[[bool], None]) -> None:
        """Asks the page to open the ports of the driver (`ports`: in, out); `opened` answers."""
        self._count += 1
        self._opening = (self._count, then)
        self._outbox.append({"kind": "open", "id": self._count, "ports": list(self.driver.SUPPORT.ports)})

    def opened(self, request: int, connected: bool) -> None:
        """The page answered the open request `request`; the answer to an earlier request is ignored."""
        if self._opening is None or self._opening[0] != request:
            return
        then, self._opening = self._opening[1], None
        self.connected = connected
        then(connected)

    def close(self) -> None:
        self.connected, self._opening = False, None
        self._outbox.append({"kind": "close"})

    def show(self, status: str) -> None:
        if status != self.status:
            self.status = status
            self._outbox.append({"kind": "status", "status": status})

    def later(self, seconds: float, call: Callable[[], None]) -> None:
        """The worker runtime sets a timer; `fire` calls `call` when it is due."""
        self._count += 1
        self._timers[self._count] = call
        self._outbox.append({"kind": "later", "id": self._count, "seconds": seconds})

    def fire(self, timer: int) -> None:
        call = self._timers.pop(timer, None)
        if call is not None:
            call()

    def now(self) -> float:
        return self.time
