"""Generic driver: controllers and notes of any device by its profile, set up by `Settings` (a driver table). Without
settings: no start message, absolute encoders, no feedback."""
from __future__ import annotations

from collections.abc import Mapping
from typing import NamedTuple

from midimap.core.events import Input, State
from midimap.core.profile import (
    ABSOLUTE,
    NOTE_OFF,
    Control,
    sourceName,
    sourceStatus,
)
from midimap.core.values import nearest
from midimap.drivers.settings import Message, Settings
from midimap.drivers.support import Support

FULL = 127
# Relative encoders: 64 is no motion in `offset`, and bit 6 marks a move down in `twos` and `signed`.
MIDDLE = 64


class Report(NamedTuple):
    """A device message that is no control input (`lcxl3`: `daw`, `mode`; generic: `ready`)."""

    name: str
    value: int


def bySource(controls: list[Control]) -> dict[str, Control]:
    return {control.source: control for control in controls}


def decode(sources: dict[str, Control], message: Message) -> Input | Report | None:
    """The control input of a 3-byte message; None for other messages and sources outside the profile."""
    if len(message) != 3:
        return None
    status, number, value = message
    control = sources.get(sourceName(status, number) or "")
    if control is None:
        return None
    if status & 0xF0 == NOTE_OFF:
        value = 0
    return Input(control.name, float(value > 0) if control.kind == "button" else value / FULL)


def ticks(value: int, encoder: str) -> int:
    """Ticks of a relative encoder message in the mode `encoder` (`offset`, `twos`, `signed`)."""
    if encoder == "offset":
        return value - MIDDLE
    if value < MIDDLE:
        return value
    return value - 2 * MIDDLE if encoder == "twos" else MIDDLE - value


def level(state: State) -> int:
    """Feedback value (0-127) of a control state: its position; full for an action, 0 when unbound."""
    if state.color is None:
        return 0
    return FULL if state.position is None else nearest(state.position * FULL)


class Generic:
    """The driver interface of `lcxl3` (`NAME`, `HANDSHAKE`, `IDENTIFY`, `SUPPORT`, `start`, `stop`, `decode`,
    `feedback`, `position`, `title`) for any controller, from its `Settings`."""

    # No identity requests: not every device answers them, and SysEx to an unknown device is left out.
    IDENTIFY = False

    def __init__(self, settings: Settings, label: str = ""):
        """`label`: the item in the menu `Driver`; empty: the name of the settings."""
        self.settings = settings
        # The name of the device on the panel; whether the device answers the start (`ready`).
        self.NAME = settings.name
        self.HANDSHAKE = settings.ready is not None
        # No settings of the `midimap` COMP: the driver table sets the encoder mode and the ports; no LED floors.
        self.SUPPORT = Support(label or settings.name, naming=settings.naming)

    def start(self, controls: list[Control], relative: bool = False) -> list[Message]:
        return list(self.settings.start)

    def stop(self) -> list[Message]:
        return list(self.settings.stop)

    def decode(self, sources: dict[str, Control], message: Message) -> Input | Report | None:
        """`ready` for the answer of the settings, ticks of a relative encoder (its own encoding, else the `encoder`
        of the settings), else the control input."""
        ready = self.settings.ready
        if ready is not None and message[:len(ready)] == ready:
            return Report("ready", 1)
        control = sources.get(sourceName(message[0], message[1]) or "") if len(message) == 3 else None
        if control is None or control.kind != "encoder":
            return decode(sources, message)
        encoding = control.encoding or self.settings.encoder
        if encoding == ABSOLUTE:
            return decode(sources, message)
        return Input(control.name, float(ticks(message[2], encoding)), relative=True)

    def feedback(self, controls: list[Control], previous: dict[str, State], states: list[State],
                 floors: Mapping[str, float]) -> list[Message]:
        """With feedback `value`: the levels that changed since the `previous` states, each as the source message of
        its control, number `index`. `floors` are not used: many devices light any value above 0 fully."""
        if self.settings.feedback != "value":
            return []
        indexed = {control.name: control for control in controls if control.index is not None}
        changed = [state for state in states if state.control in indexed
                   and (state.control not in previous or level(previous[state.control]) != level(state))]
        return [_echo(indexed[state.control], level(state)) for state in changed]

    def position(self, control: Control, value: float) -> list[Message]:
        """Nothing: feedback `value` sends encoder positions with the states."""
        return []

    def title(self, top: str, name: str, value: str) -> list[Message]:
        return []


def _echo(control: Control, value: int) -> Message:
    return (sourceStatus(control.source), control.index or 0, value)
