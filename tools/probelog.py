"""Summarises a probe log: the MIDI messages a device sent while a person moved its controls, one gesture at a time.
Per gesture, each source in the order it first arrived, with its message, values and a guess of its kind and encoding.
Method: `docs/new-device-probe.md`.

Log: tab-separated, header `port gesture seconds bytes`, one message per line, bytes in hex (`BF 0D 40`).
Run from the repo root: `uv run python -m tools.probelog <log.tsv>`."""
from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path
from typing import NamedTuple

HEADER = ("port", "gesture", "seconds", "bytes")
# Message types by the high nibble of the status byte.
TYPES = {0x80: "note", 0x90: "note", 0xA0: "poly aftertouch", 0xB0: "CC", 0xC0: "program", 0xD0: "channel pressure",
         0xE0: "pitch bend"}
# Types without a number byte.
UNNUMBERED = ("program", "channel pressure", "pitch bend")
# The types a profile `source` can name; the others need a driver or another setting of the device.
SOURCES = ("note", "CC")
# Relative encodings of the driver table (`encoder`): the values one message of up to 15 ticks can take.
SMALL = set(range(1, 16))
ENCODINGS = {"offset": set(range(49, 64)) | set(range(65, 80)), "twos": SMALL | set(range(113, 128)),
             "signed": SMALL | set(range(65, 80))}
SHOWN = 8


class Entry(NamedTuple):
    port: str
    gesture: str
    seconds: float
    message: tuple[int, ...]


class Source(NamedTuple):
    """Where a message came from: port, type, channel (1-16) and number; a message without channel by its bytes."""

    port: str
    kind: str
    channel: int = 0
    number: int = -1
    raw: tuple[int, ...] = ()


def hexed(message: tuple[int, ...]) -> str:
    return " ".join(f"{byte:02X}" for byte in message)


def parseLog(text: str) -> list[Entry]:
    """The entries of a log text. Raises on a wrong header or a line that is not four cells."""
    lines = [line.split("\t") for line in text.splitlines() if line.strip()]
    if not lines or tuple(lines[0]) != HEADER:
        raise ValueError(f"probe log: header must be {list(HEADER)}")
    entries = []
    for number, cells in enumerate(lines[1:], start=2):
        if len(cells) != len(HEADER):
            raise ValueError(f"probe log line {number}: {len(cells)} cells, not {len(HEADER)}")
        port, gesture, seconds, data = cells
        entries.append(Entry(port, gesture, float(seconds), tuple(int(token, 16) for token in data.split())))
    return entries


def sourceOf(entry: Entry) -> Source:
    status = entry.message[0]
    kind = TYPES.get(status & 0xF0)
    if kind is None:
        return Source(entry.port, "sysex" if status == 0xF0 else "system", raw=entry.message)
    number = -1 if kind in UNNUMBERED else entry.message[1]
    return Source(entry.port, kind, (status & 0x0F) + 1, number)


def label(source: Source) -> str:
    """`port 1 CC 13 ch 16`, `port 1 pitch bend ch 1`, `port 2 sysex F0 7E ... F7`."""
    if source.raw:
        return f"port {source.port} {source.kind} {hexed(source.raw)}"
    number = "" if source.number < 0 else f" {source.number}"
    return f"port {source.port} {source.kind}{number} ch {source.channel}"


def value(message: tuple[int, ...]) -> int:
    """The value of a channel message: velocity (0 for note off), controller value, 14-bit pitch bend, program."""
    if message[0] & 0xF0 == 0x80:
        return 0
    if TYPES[message[0] & 0xF0] == "pitch bend":
        return message[1] | (message[2] << 7)
    return message[-1]


def guess(kind: str, values: list[int]) -> str:
    """The profile kind and encoding the values suggest; to be confirmed with the person who moved the control."""
    if kind not in SOURCES:
        return f"{kind}: not a profile source"
    seen = set(values)
    if kind == "note":
        return f"button (note, on velocity {sorted(seen - {0}) or [0]})"
    if len(seen) <= 2 and 0 in seen:
        return f"button (on {max(seen)})"
    relative = [name for name, allowed in ENCODINGS.items() if seen <= allowed]
    if relative and 0 not in seen:
        return f"relative encoder: {' or '.join(relative)}"
    return f"absolute {min(seen)}..{max(seen)}"


def describe(source: Source, entries: list[Entry]) -> str:
    if source.raw:
        return f"{label(source)}  x{len(entries)}"
    values = [value(entry.message) for entry in entries]
    first = " ".join(str(item) for item in values[:SHOWN])
    return f"{label(source)}  x{len(values)}  first {first}  {guess(source.kind, values)}"


def pairs(sources: list[Source]) -> list[str]:
    """CC n and n + 32 (n below 32) of one port and channel: a 14-bit control (MSB, LSB)?"""
    present = set(sources)
    return [f"14-bit pair? {label(source)} with CC {source.number + 32}" for source in sources
            if source.kind == "CC" and source.number < 32 and source._replace(number=source.number + 32) in present]


def summarise(entries: list[Entry]) -> str:
    """Per gesture, in log order: each source in the order it first arrived."""
    gestures: dict[str, dict[Source, list[Entry]]] = defaultdict(lambda: defaultdict(list))
    for entry in entries:
        gestures[entry.gesture][sourceOf(entry)].append(entry)
    parts = []
    for gesture, sources in gestures.items():
        lines = [describe(source, found) for source, found in sources.items()]
        parts.append("\n".join([f"# {gesture or '(no gesture)'}", *lines, *pairs(list(sources))]))
    return "\n\n".join(parts)


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python -m tools.probelog <log.tsv>")
        return 2
    print(summarise(parseLog(Path(sys.argv[1]).read_text(encoding="utf-8"))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
