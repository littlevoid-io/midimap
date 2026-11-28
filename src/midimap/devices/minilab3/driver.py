"""Arturia MiniLab 3 driver, DAW program: pad colours of bank A, two lines of display text, the values of the knobs
and the clicks of the main encoder. Name, ports, the DAW
connect and its answer: `driver.tsv`; protocol and marks: `notes.md`."""
from __future__ import annotations

from midimap.core.events import Input
from midimap.core.profile import Control
from midimap.core.values import nearest
from midimap.drivers.driver import Driver
from midimap.drivers.midi import FULL, Color, Message, printable, sysex

HEADER = (0xF0, 0x00, 0x20, 0x6B, 0x7F, 0x42)
# Pad RGB `02 02 16 <id> <R> <G> <B>`: pads 1-8 of bank A are notes 36-43 and ids 34-3B.
PAD, FIRST_NOTE, FIRST_ID, PADS = (0x02, 0x02, 0x16), 36, 0x34, 8
# Two lines of text, shown while connected: `04 02 60 1F 02 01 00 01 <line 1> 00 02 <line 2> 00`.
DISPLAY, SECOND, END = (0x04, 0x02, 0x60, 0x1F, 0x02, 0x01, 0x00, 0x01), (0x00, 0x02), 0x00
# Characters the screen shows of line 1 and of line 2, in its larger type (probed with the alphabet).
FIRST_LINE, SECOND_LINE = 21, 16
# Knob value `21 10 40 <id> 00 <value>`: knobs 1-8, by their CC, are ids 07-0E.
KNOB, FIRST_KNOB, KNOBS = (0x21, 0x10, 0x40), 0x07, (86, 87, 89, 90, 110, 111, 116, 117)
# The main encoder sends 65 and up for clicks right, 62 and down for clicks left; never 63 or 64.
LEFT = 63
# Brightness of a pad at level 0: the default `Ledminbutton` of the menu's first driver.
LED_MIN = 0.15


class MiniLab(Driver):
    IDENTIFY = True
    FLOORS = dict.fromkeys(["button"], LED_MIN)

    def input(self, sources: dict[str, Control], message: Message) -> Input | None:
        """A click left counts from 63, one tick less than `offset` reads: left and right then step alike."""
        found = super().input(sources, message)
        if found is None or not found.relative or message[2] > LEFT:
            return found
        return found._replace(value=found.value + 1)

    def position(self, control: Control, value: float) -> list[Message]:
        """Sets the value a knob holds: its next turn goes on from there."""
        if control.index not in KNOBS:
            return []
        return [sysex(HEADER, *KNOB, FIRST_KNOB + KNOBS.index(control.index), 0x00, nearest(value * FULL))]

    def light(self, control: Control, index: int, color: Color) -> list[Message]:
        """The pads only: `mainpress` and `shift` are buttons without an LED."""
        pad = index - FIRST_NOTE
        return [sysex(HEADER, *PAD, FIRST_ID + pad, *color)] if 0 <= pad < PADS else []

    def title(self, preset: str, page: str, note: str) -> list[Message]:
        """The preset on line 1; the page and its note on line 2."""
        second = f"{page} {note}" if note else page
        return [sysex(HEADER, *DISPLAY, *printable(preset[:FIRST_LINE]), *SECOND,
                      *printable(second[:SECOND_LINE]), END)]
