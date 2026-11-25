"""The device port of the mapper (`docs/ports.md`): the controller the host drives, and the interface of its driver
(`drivers/`). What the device is sent: `feedback.py`."""
from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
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
    """The controller the host drives: feedback reaches it while it is `ready`, as messages of its driver."""

    @property
    def ready(self) -> bool:
        ...

    def current(self) -> Driver:
        """The driver in use."""
        ...

    def relative(self) -> bool:
        """True when the encoders send ticks: they get no positions."""
        ...

    def floors(self) -> Mapping[str, float]:
        """The LED brightness at position 0 per kind (`Ledmin<kind>`)."""
        ...

    def status(self) -> str:
        """The status of the device, for the panel (`Status`)."""
        ...

    def send(self, messages: list[Message]) -> None:
        ...
