"""Novation Launch Control XL 3 driver, DAW mode (second USB port). Protocol and probe notes: `profiles/lcxl3.md`."""
from __future__ import annotations

from collections.abc import Mapping

import littlelib.midi.mapper.drivers.identity as identity
from littlelib.midi.mapper.core.events import Input, State
from littlelib.midi.mapper.core.lights import level
from littlelib.midi.mapper.core.profile import Control
from littlelib.midi.mapper.core.values import nearest
from littlelib.midi.mapper.drivers.generic import FULL, Message, Report
from littlelib.midi.mapper.drivers.generic import decode as decodeControl
from littlelib.midi.mapper.drivers.support import Naming, Support

# The name of the device on the panel.
NAME = "Launch Control XL 3"
# The device answers the start: it is ready once it echoed the enable message.
HANDSHAKE = True
# The device answers the identity request (`identity.py`): a host sees another host on it.
IDENTIFY = True
HEADER = (0xF0, 0x00, 0x20, 0x29, 0x02, 0x15)
END = 0xF7
DAW = (0x9F, 0x0C)
# Feature controls and mode reports: controllers on channel 7.
FEATURES = 0xB6
MODE = 30
# One controller per encoder row switches it between absolute (0) and relative (127).
RELATIVE_ROWS = (69, 72, 73)
# Encoders and faders: controllers on channel 16. A relative encoder sends controller index + 64, value 64 + ticks.
ANALOG = 0xBF
RELATIVE_OFFSET = 64
RGB = (0x01, 0x53)
CONFIGURE, TEXT = 0x04, 0x06
STATIONARY = 0x35
# Display configs: name and text value, shown on change and touch; title, name and value; show.
NAME_VALUE, TITLE_NAME_VALUE, SHOW = 0x61, 0x02, 0x7F
# Default brightness of an LED whose control is at position 0 (`Ledmin<kind>`): a button that is off, an encoder at
# its minimum.
LED_MIN = 0.15
# The kinds with an LED: the faders of the XL3 have none.
LIT = ("encoder", "button")
# The brightness at position 0 per kind with an LED.
Floors = Mapping[str, float]
FLOORS: Floors = dict.fromkeys(LIT, LED_MIN)
# The ports of a unit (`LCXL3 1`): the DAW port first (Windows: the second USB port, `MIDIIN2`, `MIDIOUT2`; macOS,
# not verified: `DAW`), then the plain port. `MIDIOUT3` and `MIDIOUT4` are the DIN outputs: gear plugged in there would
# get the start.
NAMING = Naming("LCXL3", roles=(("MIDIIN2", "MIDIOUT2"), ("DAW", "DAW")), excluded=("MIDIOUT3", "MIDIOUT4"))
# Relative encoders, LED floors, the naming of its ports, the profile.
SUPPORT = Support(NAME, relative=True, floors=FLOORS, naming=NAMING, profile="lcxl3.tsv")


def sysex(*data: int) -> Message:
    return (*HEADER, *data, END)


def text(target: int, field: int, value: str) -> Message:
    """Sets a display field; characters outside ASCII 20-7E hex become `?`."""
    codes = [ord(char) if 0x20 <= ord(char) <= 0x7E else ord("?") for char in value]
    return sysex(TEXT, target, field, *codes)


def start(controls: list[Control], relative: bool = False) -> list[Message]:
    """Enables DAW mode (off first: the device answers the enable message only on a change), sets the encoder rows
    absolute or relative, and lets every encoder and fader show its name and text value."""
    rows = [(FEATURES, row, FULL if relative else 0) for row in RELATIVE_ROWS]
    displays = [sysex(CONFIGURE, control.index, NAME_VALUE) for control in controls
                if control.kind != "button" and control.index is not None]
    return [(*DAW, 0), (*DAW, FULL), *rows, *displays]


def stop() -> list[Message]:
    return [(*DAW, 0)]


def decode(sources: dict[str, Control], message: Message) -> Input | Report | None:
    """Control input, relative encoder ticks, or a report: `daw` (the enable echo), `mode` (1, 2: DAW modes),
    `identity` (an identity request or answer)."""
    if len(message) != 3:
        return identity.decode(message)
    status, number, value = message
    if (status, number) == DAW:
        return Report("daw", value)
    if (status, number) == (FEATURES, MODE):
        return Report("mode", value)
    encoder = sources.get(f"ch16ctrl{number - RELATIVE_OFFSET}") if status == ANALOG else None
    if encoder is not None and encoder.kind == "encoder":
        return Input(encoder.name, float(value - RELATIVE_OFFSET), relative=True)
    return decodeControl(sources, message)


def feedback(controls: list[Control], previous: dict[str, State], states: list[State],
             floors: Floors = FLOORS) -> list[Message]:
    """Messages that bring the device from the `previous` states (by control; empty: unknown) to `states`: colors of
    buttons and encoders, names and value texts of encoders and faders. Unchanged fields send nothing. `floors`: the
    brightness of an LED at position 0, per kind."""
    indexed = {control.name: control for control in controls if control.index is not None}
    return [message for state in states if state.control in indexed
            for message in _changes(indexed[state.control], previous.get(state.control), state, floors)]


def position(control: Control, value: float) -> list[Message]:
    """Sets the position of an absolute encoder."""
    return [] if control.index is None else [(ANALOG, control.index, nearest(value * FULL))]


def title(top: str, name: str, value: str) -> list[Message]:
    """Shows three lines on the stationary display."""
    lines = [text(STATIONARY, field, line) for field, line in enumerate((top, name, value))]
    return [sysex(CONFIGURE, STATIONARY, TITLE_NAME_VALUE), *lines, sysex(CONFIGURE, STATIONARY, SHOW)]


def _changes(control: Control, before: State | None, state: State, floors: Floors) -> list[Message]:
    index = control.index or 0
    messages: list[Message] = []
    floor = floors.get(control.kind)
    if floor is not None and (before is None or lit(before, floor) != lit(state, floor)):
        messages.append(sysex(*RGB, index, *lit(state, floor)))
    if control.kind == "button":
        return messages
    if before is None or before.label != state.label:
        messages.append(text(index, 0, state.label))
    if before is None or before.text != state.text:
        messages.append(text(index, 1, state.text))
    return messages


def brightness(position: float | None, floor: float) -> float:
    """Brightness of an LED: from `floor` at level 0 to 1 at level 1; full without a level (an action)."""
    return 1.0 if position is None else floor + (1 - floor) * position


def lit(state: State, floor: float) -> tuple[int, ...]:
    """LED color (0-127 per channel): the state's color at the brightness of its level (`core/lights.py` `level`: a
    switch off or on, a step at its index, a float at its position); black when unbound."""
    if state.color is None:
        return (0, 0, 0)
    bright = brightness(level(state), floor)
    return tuple(nearest(int(state.color[i:i + 2], 16) / 255 * FULL * bright) for i in (0, 2, 4))
