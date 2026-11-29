"""The device port of the browser host (`core/device.py`). Web MIDI lives on the page: each request is a message of the
outbox, answered by an input of the bridge (`inputs.py`): the port names seen, the ports opened, a timer due. The clock
is the time of the input being handled, in seconds since the epoch, as the page stamps MIDI input
(`web/src/host/midi.ts`)."""
from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from midimap.core.candidates import Pair
    from midimap.drivers.driver import Driver
    from midimap.drivers.midi import Message

# A message to the page (`FromWorker` of `web/src/host/messages.ts`), or a timer for the worker runtime (`later`).
Out = dict[str, Any]
# What takes the port names of the page: the inputs and the outputs it sees.
Scanned = Callable[[list[str], list[str]], None]
CLOSED = ("", "")


class BrowserDevice:
    """`Device` on `driver`; `ticks`: relative encoders; `choice`: the ports the app set (both empty: found by name).
    `time` is set by the bridge for each input. `connected`: the page opened the ports at the last answer; messages
    are sent only then. `absent` (set by `Devices`): `auto` found no device; `seek` chooses again (`Bridge`)."""

    def __init__(self, driver: Driver, ticks: bool, choice: Pair, outbox: list[Out], seek: Callable[[], None]):
        self.driver, self.ticks, self.choice, self._outbox, self._seek = driver, ticks, choice, outbox, seek
        self.absent = False
        self.time = 0.0
        self.status = ""
        self.connected = False
        # The scan and the open request waiting for their answers, with their `then`; requests and timers count up
        # from 1.
        self._scanning: tuple[int, Scanned] | None = None
        self._opening: tuple[int, Pair, Callable[[bool], None]] | None = None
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

    def chosen(self) -> Pair:
        return self.choice

    def scan(self, then: Scanned) -> None:
        """Asks the page for the names of its MIDI ports; `scanned` answers."""
        self._scanning = (self._request("scan"), then)

    def scanned(self, request: int, inputs: list[str], outputs: list[str]) -> None:
        """The page answered the scan `request`; the answer to an earlier request is ignored."""
        if self._scanning is None or self._scanning[0] != request:
            return
        then, self._scanning = self._scanning[1], None
        then(inputs, outputs)

    def open(self, ports: Pair, then: Callable[[bool], None]) -> None:
        """Asks the page to open `ports` (in, out); `opened` answers."""
        self._opening = (self._request("open", ports=list(ports)), ports, then)

    def opened(self, request: int, connected: bool) -> None:
        """The page answered the open request `request`, and gets the ports open; the answer to an earlier request
        is ignored."""
        if self._opening is None or self._opening[0] != request:
            return
        _, ports, then = self._opening
        self._opening, self.connected = None, connected
        self._outbox.append({"kind": "ports", "ports": list(ports if connected else CLOSED)})
        then(connected)

    def close(self) -> None:
        self.connected, self._scanning, self._opening = False, None, None
        self._outbox += [{"kind": "close"}, {"kind": "ports", "ports": list(CLOSED)}]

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

    def missing(self) -> bool:
        return self.absent

    def seek(self) -> None:
        self._seek()

    def _request(self, kind: str, **fields: Any) -> int:
        """Posts a request of `kind` to the page; returns its id."""
        self._count += 1
        self._outbox.append({"kind": kind, "id": self._count, **fields})
        return self._count
