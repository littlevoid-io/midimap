"""Summarises a probe log: every message a device sent, every message sent to it and every answer of the person at the
controls, by request label. Per label, each source in the order it first arrived, with its values and a guess of its
kind and encoding. Method: `docs/agents/new-device.md`.

Log: tab-separated, header `port gesture seconds bytes`, one row per message, append-only for a whole probe run.
`port`: `<n>` received on input n, `out<n>` sent on output n, `human` an answer (its text in `bytes`). Bytes in hex.
Run from the repo root: `uv run python -m tools.probelog <log.tsv> [<label> ...]` (labels: only those requests)."""
from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path
from typing import NamedTuple

from tools.probekinds import UNNUMBERED, guess, kindOf, spread, value

HEADER = ("port", "gesture", "seconds", "bytes")
HUMAN, SENT = "human", "out"
SYSEX = 0xF0
SHOWN = 8


class Entry(NamedTuple):
    port: str
    gesture: str
    seconds: float
    message: tuple[int, ...]
    # The answer of a `human` row.
    text: str = ""


class Source(NamedTuple):
    """Where a row came from: port, type, channel (1-16) and number; a message without channel or a sent one by its
    bytes; an answer by its text and its place in the log."""

    port: str
    kind: str
    channel: int = 0
    number: int = -1
    raw: tuple[int, ...] = ()
    text: str = ""


def hexed(message: tuple[int, ...]) -> str:
    return " ".join(f"{byte:02X}" for byte in message)


def entry(cells: list[str]) -> Entry:
    port, gesture, seconds, data = cells
    if port == HUMAN:
        return Entry(port, gesture, float(seconds), (), data)
    return Entry(port, gesture, float(seconds), tuple(int(token, 16) for token in data.split()))


def parseLog(text: str) -> list[Entry]:
    """The entries of a log text. Raises on a wrong header or a line that is not four cells."""
    lines = [line.split("\t") for line in text.splitlines() if line.strip()]
    if not lines or tuple(lines[0]) != HEADER:
        raise ValueError(f"probe log: header must be {list(HEADER)}")
    for number, cells in enumerate(lines[1:], start=2):
        if len(cells) != len(HEADER):
            raise ValueError(f"probe log line {number}: {len(cells)} cells, not {len(HEADER)}")
    return [entry(cells) for cells in lines[1:]]


def received(entries: list[Entry]) -> list[Entry]:
    """The rows of messages the device sent."""
    return [item for item in entries if item.port != HUMAN and not item.port.startswith(SENT)]


def sourceOf(item: Entry, place: int) -> Source:
    if item.port == HUMAN:
        return Source(item.port, "answer", number=place, text=item.text)
    if item.port.startswith(SENT):
        return Source(item.port, "sent", raw=item.message)
    kind = kindOf(item.message)
    if kind is None:
        return Source(item.port, "sysex" if item.message[0] == SYSEX else "system", raw=item.message)
    number = -1 if kind in UNNUMBERED else item.message[1]
    return Source(item.port, kind, (item.message[0] & 0x0F) + 1, number)


def label(source: Source) -> str:
    """`port 1 CC 13 ch 16`, `port 1 pitch bend ch 1`, `port 2 sysex F0 7E ... F7`, `sent out1 ...`, `human: yes`."""
    if source.kind == "answer":
        return f"human: {source.text}"
    if source.kind == "sent":
        return f"sent {source.port} {hexed(source.raw)}"
    if source.raw:
        return f"port {source.port} {source.kind} {hexed(source.raw)}"
    number = "" if source.number < 0 else f" {source.number}"
    return f"port {source.port} {source.kind}{number} ch {source.channel}"


def describe(source: Source, entries: list[Entry]) -> str:
    if source.kind == "answer":
        return label(source)
    if source.raw:
        return f"{label(source)}  x{len(entries)}"
    values = [value(item.message) for item in entries]
    first = " ".join(str(item) for item in values[:SHOWN])
    return f"{label(source)}  x{len(values)}  first {first}  values {spread(values)}  {guess(source.kind, values)}"


def pairs(sources: list[Source]) -> list[str]:
    """CC n and n + 32 (n below 32) of one port and channel: a 14-bit control (MSB, LSB)?"""
    present = set(sources)
    return [f"14-bit pair? {label(source)} with CC {source.number + 32}" for source in sources
            if source.kind == "CC" and source.number < 32 and source._replace(number=source.number + 32) in present]


def summarise(entries: list[Entry], gestures: tuple[str, ...] = ()) -> str:
    """Per label, in log order (only `gestures` when given): each source in the order it first arrived."""
    grouped: dict[str, dict[Source, list[Entry]]] = defaultdict(lambda: defaultdict(list))
    for place, item in enumerate(entries):
        if not gestures or item.gesture in gestures:
            grouped[item.gesture][sourceOf(item, place)].append(item)
    parts = []
    for gesture, sources in grouped.items():
        lines = [describe(source, found) for source, found in sources.items()]
        parts.append("\n".join([f"# {gesture or '(no label)'}", *lines, *pairs(list(sources))]))
    return "\n\n".join(parts)


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python -m tools.probelog <log.tsv> [<label> ...]")
        return 2
    print(summarise(parseLog(Path(sys.argv[1]).read_text(encoding="utf-8")), tuple(sys.argv[2:])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
