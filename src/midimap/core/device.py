"""The device port of `core` (`docs/dev/architecture.md#host-ports`): the controller the host drives, by its driver
(`drivers/driver.py`). What the device is sent: `feedback.py`; its start, readiness and reconnects: `connection.py`;
its ports: `detection.py`."""
from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from midimap.core.candidates import Pair
    from midimap.drivers.driver import Driver
    from midimap.drivers.midi import Message


class Device(Protocol):
    """The controller the host drives, its ports and the clock of the host (seconds)."""

    def current(self) -> Driver:
        """The driver in use."""
        ...

    def relative(self) -> bool:
        """True when the encoders send ticks: they get no positions."""
        ...

    def floors(self) -> Mapping[str, float]:
        """The LED brightness at position 0 per kind (`Ledmin<kind>`)."""
        ...

    def send(self, messages: list[Message]) -> None:
        """Sends while the ports are open."""
        ...

    def chosen(self) -> Pair:
        """The in and out port names set by hand (TouchDesigner: `Inport`, `Outport`); both empty: found by name."""
        ...

    def scan(self, then: Callable[[list[str], list[str]], None]) -> None:
        """Calls `then` with the names of the MIDI inputs and outputs the host sees."""
        ...

    def open(self, ports: Pair, then: Callable[[bool], None]) -> None:
        """Opens `ports` (in, out; empty: none) in place of those open; calls `then` once they are open, with True
        when every port that is set opened."""
        ...

    def close(self) -> None:
        ...

    def show(self, status: str) -> None:
        """Shows the status of the device (TouchDesigner: `Status`)."""
        ...

    def later(self, seconds: float, call: Callable[[], None]) -> None:
        """Calls `call` after `seconds`, once."""
        ...

    def now(self) -> float:
        """The clock of the host in seconds: the time of a start, against which reports are received."""
        ...

    def missing(self) -> bool:
        """True while the automatic choice of the host found no device: the generic driver runs in its place."""
        ...

    def seek(self) -> None:
        """Chooses the device again: another device found loads its profile and starts; none: the host calls
        `Connection.retry.failed`."""
        ...
