"""Generic driver: controllers and notes of any device by its profile. No feedback."""
from __future__ import annotations

from collections.abc import Mapping
from typing import NamedTuple

from littlelib.midi.surface.core.events import Input, State
from littlelib.midi.surface.core.profile import NOTE_OFF, Control, sourceName

# One MIDI message as its bytes.
Message = tuple[int, ...]
FULL = 127
# The name of the device on the screen map.
NAME = "MIDI controller"


class Report(NamedTuple):
    """A device message that is no control input (`lcxl3`: `daw`, `mode`)."""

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


def start(controls: list[Control], relative: bool = False) -> list[Message]:
    return []


def stop() -> list[Message]:
    return []


def feedback(controls: list[Control], previous: dict[str, State], states: list[State],
             floors: Mapping[str, float]) -> list[Message]:
    return []


def position(control: Control, value: float) -> list[Message]:
    return []


def title(top: str, name: str, value: str) -> list[Message]:
    return []
