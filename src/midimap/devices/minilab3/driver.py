"""Arturia MiniLab 3 driver, DAW program: pad colours of bank A and two lines of display text. Name, ports, the DAW
connect and its answer: `driver.tsv`; protocol and marks: `notes.md`."""
from __future__ import annotations

from midimap.core.profile import Control
from midimap.drivers.driver import Driver
from midimap.drivers.midi import Color, Message, printable, sysex

HEADER = (0xF0, 0x00, 0x20, 0x6B, 0x7F, 0x42)
# Pad RGB `02 02 16 <id> <R> <G> <B>`: pads 1-8 of bank A are notes 36-43 and ids 34-3B.
PAD, FIRST_NOTE, FIRST_ID, PADS = (0x02, 0x02, 0x16), 36, 0x34, 8
# Two lines of text, shown while connected: `04 02 60 1F 02 01 00 01 <line 1> 00 02 <line 2> 00`.
DISPLAY, SECOND, END = (0x04, 0x02, 0x60, 0x1F, 0x02, 0x01, 0x00, 0x01), (0x00, 0x02), 0x00
# Characters the screen shows of line 1 and of line 2, in its larger type (probed with the alphabet).
FIRST_LINE, SECOND_LINE = 21, 16
# Brightness of a pad at level 0: the default `Ledminbutton` of the menu's first driver.
LED_MIN = 0.15


class MiniLab(Driver):
    IDENTIFY = True
    FLOORS = dict.fromkeys(["button"], LED_MIN)

    def light(self, control: Control, index: int, color: Color) -> list[Message]:
        """The pads only: `mainpress` and `shift` are buttons without an LED."""
        pad = index - FIRST_NOTE
        return [sysex(HEADER, *PAD, FIRST_ID + pad, *color)] if 0 <= pad < PADS else []

    def title(self, preset: str, page: str, note: str) -> list[Message]:
        """The preset on line 1; the page and its note on line 2."""
        second = f"{page} {note}" if note else page
        return [sysex(HEADER, *DISPLAY, *printable(preset[:FIRST_LINE]), *SECOND,
                      *printable(second[:SECOND_LINE]), END)]
