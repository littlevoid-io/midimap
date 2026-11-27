"""MIDI bytes of every driver (`driver.py`): a message as a tuple of bytes, the report of a device answer, and the
helpers of a device driver: SysEx framing, relative encoder ticks, display text, LED colours."""
from __future__ import annotations

from typing import NamedTuple

from midimap.core.profile import NOTE_OFF, PITCH_BEND
from midimap.core.values import nearest

Message = tuple[int, ...]
# 7-bit red, green and blue of an LED.
Color = tuple[int, int, int]
# Status bytes start at 80 hex; SysEx runs from F0 to F7; data bytes are 0-127.
STATUS, SYSEX, END = 0x80, 0xF0, 0xF7
FULL = 127
# The highest value of a 14-bit pitch bend.
BEND = 16383
# Relative encoders: 64 is no motion in `offset`, and bit 6 marks a move down in `twos` and `signed`.
MIDDLE = 64
# The report of a device answer that makes it ready (`Driver.report`); its value 1 ready, 0 not.
READY = "ready"


class Report(NamedTuple):
    """A device message that is no control input: a device answer (`Driver.report`) or `identity`."""

    name: str
    value: int


def sysex(header: Message, *data: int) -> Message:
    """The SysEx message of `header` (from `F0`, with the manufacturer and model bytes) and `data`, closed by `F7`.
    Raises on a data byte outside 0-127."""
    if header[:1] != (SYSEX,) or any(not 0 <= byte < STATUS for byte in (*header[1:], *data)):
        raise ValueError(f"not a SysEx header {header} with data bytes {data}")
    return (*header, *data, END)


def ticks(value: int, encoding: str) -> int:
    """Ticks of a relative encoder message in the encoding `offset` (64 + ticks), `twos` or `signed`."""
    if encoding == "offset":
        return value - MIDDLE
    if value < MIDDLE:
        return value
    return value - 2 * MIDDLE if encoding == "twos" else MIDDLE - value


def scaled(message: Message) -> float:
    """The value of a 3-byte CC, note or pitch bend message as 0..1: value / 127, 0 for a note off, a pitch bend's 14
    bits / 16383."""
    kind = message[0] & 0xF0
    if kind == PITCH_BEND:
        return (message[2] << 7 | message[1]) / BEND
    return 0.0 if kind == NOTE_OFF else message[2] / FULL


def printable(text: str) -> tuple[int, ...]:
    """The ASCII codes of `text` for a display: characters outside 20-7E hex become `?`."""
    return tuple(ord(char) if 0x20 <= ord(char) <= 0x7E else ord("?") for char in text)


def rgb(color: str | None, brightness: float) -> Color:
    """The 7-bit RGB of the colour `rrggbb` at `brightness` (0..1); black without a colour."""
    if color is None:
        return (0, 0, 0)
    red, green, blue = (nearest(int(color[i:i + 2], 16) / 255 * FULL * brightness) for i in (0, 2, 4))
    return red, green, blue
