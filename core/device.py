"""The device port of the mapper (`docs/ports.md`): the controller the host drives, and the interface of its driver
(`drivers/`). What the device is sent: `feedback.py`; its start, readiness and reconnects: `connection.py`; its ports:
`detection.py`."""
from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.candidates import Pair
    from littlelib.midi.mapper.core.events import Input, State
    from littlelib.midi.mapper.core.profile import Control
    from littlelib.midi.mapper.drivers.generic import Report
    from littlelib.midi.mapper.drivers.settings import Message
    from littlelib.midi.mapper.drivers.support import Support


class Driver(Protocol):
    """A driver: a module of `drivers/` (`lcxl3`) or a `Generic` driver set up by its settings."""

    @property
    def NAME(self) -> str:
        """The name of the device on the panel."""
        ...

    @property
    def HANDSHAKE(self) -> bool:
        """True when the device answers the start: it is ready once it did."""
        ...

    @property
    def IDENTIFY(self) -> bool:
        """True when the device answers the identity request: the host sees another host on it (`sharing.py`)."""
        ...

    @property
    def SUPPORT(self) -> Support:
        ...

    def start(self, controls: list[Control], relative: bool = False) -> list[Message]:
        ...

    def stop(self) -> list[Message]:
        ...

    def decode(self, sources: dict[str, Control], message: Message) -> Input | Report | None:
        """The control input or the report of a device message, by the controls of each source."""
        ...

    def feedback(self, controls: list[Control], previous: dict[str, State], states: list[State],
                 floors: Mapping[str, float]) -> list[Message]:
        """The messages that bring the device from the `previous` states (by control; empty: unknown) to `states`."""
        ...

    def position(self, control: Control, value: float) -> list[Message]:
        ...

    def title(self, top: str, name: str, value: str) -> list[Message]:
        ...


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
