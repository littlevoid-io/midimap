"""Novation Launch Control XL 3 driver, DAW mode (second USB port). Name and ports: `driver.tsv`; protocol and probe
notes: `notes.md`."""
from __future__ import annotations

from midimap.core.events import Input
from midimap.core.profile import Control
from midimap.core.values import nearest
from midimap.drivers.driver import Driver
from midimap.drivers.midi import FULL, Color, Message, Report, printable, sysex, ticks

HEADER = (0xF0, 0x00, 0x20, 0x29, 0x02, 0x15)
DAW = (0x9F, 0x0C)
# Feature controls and mode reports: controllers on channel 7.
FEATURES = 0xB6
MODE = 30
# Device modes in which the host owns the controls: DAW Mixer, DAW Control.
HOST_MODES = (1, 2)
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
# Default brightness of an LED whose control is at level 0: a button that is off, an encoder at its minimum.
LED_MIN = 0.15
# The kinds with an LED: the faders of the XL3 have none.
LIT = ("encoder", "button")


def field(target: int, number: int, text: str) -> Message:
    """Sets field `number` of a display to `text`."""
    return sysex(HEADER, TEXT, target, number, *printable(text))


class LaunchControl(Driver):
    HANDSHAKE = True
    IDENTIFY = True
    RELATIVE = True
    FLOORS = dict.fromkeys(LIT, LED_MIN)

    def connect(self, controls: list[Control], relative: bool) -> list[Message]:
        """Enables DAW mode (off first: the device answers the enable message only on a change), sets the encoder rows
        absolute or relative, and lets every encoder and fader show its name and text value."""
        rows = [(FEATURES, row, FULL if relative else 0) for row in RELATIVE_ROWS]
        displays = [sysex(HEADER, CONFIGURE, control.index, NAME_VALUE) for control in controls
                    if control.kind != "button" and control.index is not None]
        return [(*DAW, 0), (*DAW, FULL), *rows, *displays]

    def disconnect(self) -> list[Message]:
        return [(*DAW, 0)]

    def report(self, message: Message) -> Report | None:
        """`daw`: the enable echo; `mode`: the mode report."""
        if len(message) == 3 and message[:2] == DAW:
            return Report("daw", message[2])
        if len(message) == 3 and message[:2] == (FEATURES, MODE):
            return Report("mode", message[2])
        return super().report(message)

    def ready(self, report: Report) -> bool:
        """Ready in DAW mode and in the host modes."""
        return report.value in HOST_MODES if report.name == "mode" else bool(report.value)

    def input(self, sources: dict[str, Control], message: Message) -> Input | None:
        """Relative encoder ticks (`offset`) on their own controllers, else as the table decodes."""
        relative = len(message) == 3 and message[0] == ANALOG
        encoder = sources.get(f"ch16ctrl{message[1] - RELATIVE_OFFSET}") if relative else None
        if encoder is not None and encoder.kind == "encoder":
            return Input(encoder.name, float(ticks(message[2], "offset")), relative=True)
        return super().input(sources, message)

    def light(self, control: Control, index: int, color: Color) -> list[Message]:
        return [sysex(HEADER, *RGB, index, *color)]

    def label(self, control: Control, index: int, text: str) -> list[Message]:
        return [] if control.kind == "button" else [field(index, 0, text)]

    def value(self, control: Control, index: int, text: str) -> list[Message]:
        return [] if control.kind == "button" else [field(index, 1, text)]

    def position(self, control: Control, value: float) -> list[Message]:
        """Sets the position of an absolute encoder."""
        return [] if control.index is None else [(ANALOG, control.index, nearest(value * FULL))]

    def title(self, preset: str, page: str, note: str) -> list[Message]:
        """Shows three lines on the stationary display."""
        lines = [field(STATIONARY, number, line) for number, line in enumerate((preset, page, note))]
        return [sysex(HEADER, CONFIGURE, STATIONARY, TITLE_NAME_VALUE), *lines, sysex(HEADER, CONFIGURE, STATIONARY, SHOW)]
