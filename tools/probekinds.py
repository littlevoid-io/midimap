"""Message types, values and kind guesses of the messages in a probe log (`tools/probelog.py`)."""
from __future__ import annotations

from collections import Counter

# Message types by the high nibble of the status byte.
TYPES = {0x80: "note", 0x90: "note", 0xA0: "poly aftertouch", 0xB0: "CC", 0xC0: "program", 0xD0: "channel pressure",
         0xE0: "pitch bend"}
NOTE_OFF = 0x80
# Types without a number byte.
UNNUMBERED = ("program", "channel pressure", "pitch bend")
# The types a profile `source` can name; the others need a driver or another setting of the device.
SOURCES = ("note", "CC", "pitch bend")
# Relative encodings of the driver table (`encoder`): the values one message of up to 15 ticks can take.
SMALL = set(range(1, 16))
ENCODINGS = {"offset": set(range(49, 64)) | set(range(65, 80)), "twos": SMALL | set(range(113, 128)),
             "signed": SMALL | set(range(65, 80))}
# Up to this many distinct values are listed with their counts; more are shown as a range.
LISTED = 6


def kindOf(message: tuple[int, ...]) -> str | None:
    """The type of a channel message; None for SysEx and system messages."""
    return TYPES.get(message[0] & 0xF0)


def value(message: tuple[int, ...]) -> int:
    """The value of a channel message: velocity (0 for note off), controller value, 14-bit pitch bend, program."""
    if message[0] & 0xF0 == NOTE_OFF:
        return 0
    if kindOf(message) == "pitch bend":
        return message[1] | (message[2] << 7)
    return message[-1]


def spread(values: list[int]) -> str:
    """`62x3 65x12` for a few distinct values (ticks of a relative encoder), else `0..127, 98 distinct`."""
    counts = Counter(values)
    if len(counts) <= LISTED:
        return " ".join(f"{item}x{count}" for item, count in sorted(counts.items()))
    return f"{min(counts)}..{max(counts)}, {len(counts)} distinct"


def guess(kind: str, values: list[int]) -> str:
    """The profile kind and encoding the values suggest, whatever their order or extra moves; to be confirmed."""
    if kind not in SOURCES:
        return f"{kind}: not a profile source"
    seen = set(values)
    if kind == "pitch bend":
        return f"fader (pitch, {min(seen)}..{max(seen)} of 0..16383)"
    if kind == "note":
        return f"button (note, on velocity {sorted(seen - {0}) or [0]})"
    if len(seen) <= 2 and 0 in seen:
        return f"button (on {max(seen)})"
    relative = [name for name, allowed in ENCODINGS.items() if seen <= allowed]
    if relative and 0 not in seen:
        return f"relative encoder: {' or '.join(relative)}"
    return f"absolute {min(seen)}..{max(seen)}"
