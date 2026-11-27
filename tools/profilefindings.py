"""Findings on a parsed device profile that the parser does not raise: grid cells taken twice, feedback addresses taken
twice, numbers missing inside a run of sources, icons the panel cannot draw, controls auto-map leaves out. Used by
`tools/profilecheck.py`."""
from __future__ import annotations

import re
from collections import defaultdict
from itertools import pairwise
from pathlib import Path

from midimap.core.profile import FIXED, SOURCE, Control, sourceName, sourceStatus

REPO = Path(__file__).resolve().parents[1]
ICONS_FILE = REPO / "web" / "src" / "icons.ts"
# An entry of `ICONS` in `icons.ts`: `'chevron-up': symbol(` or `circle: symbol(`.
ICON_ENTRY = re.compile(r"^\s*'?([a-z][a-z-]*)'?: symbol\(", re.MULTILINE)
# Numbers missing between two sources of one channel and message type that count as a gap; wider ones are blocks.
GAP = 2
TYPES = {"ctrl": "CC", "n": "note", "pitch": "pitch bend"}


def describe(source: str) -> str:
    """`ch16ctrl13` -> `CC 13 ch 16 (BF 0D)`, `ch1pitch` -> `pitch bend ch 1 (E0)`."""
    match = SOURCE.match(source)
    if match is None:
        return "-"
    if not match[3]:
        return f"{TYPES[match[2]]} ch {match[1]} ({sourceStatus(source):02X})"
    return f"{TYPES[match[2]]} {match[3]} ch {match[1]} ({sourceStatus(source):02X} {int(match[3]):02X})"


def cells(control: Control) -> list[tuple[int, int]]:
    return [(control.row + down, control.column + right)
            for down in range(control.height) for right in range(control.width)]


def overlaps(controls: list[Control]) -> list[str]:
    """Grid cells that two or more controls take."""
    taken: dict[tuple[int, int], list[str]] = defaultdict(list)
    for control in controls:
        for cell in cells(control):
            taken[cell].append(control.name)
    return [f"cell {row},{column} taken by {names}" for (row, column), names in sorted(taken.items()) if len(names) > 1]


def collisions(controls: list[Control]) -> list[str]:
    """Feedback addresses (message type and channel of the source, number `index`) that two or more controls share."""
    addressed: dict[tuple[int, int], list[str]] = defaultdict(list)
    for control in controls:
        if control.source and control.index is not None:
            addressed[(sourceStatus(control.source), control.index)].append(control.name)
    return [f"feedback {status:02X} {index:02X} shared by {names}"
            for (status, index), names in sorted(addressed.items()) if len(names) > 1]


def gaps(controls: list[Control]) -> list[str]:
    """Numbers of at most `GAP` missing between two sources of one channel and message type: a control not listed?"""
    numbers: dict[str, list[int]] = defaultdict(list)
    for control in controls:
        match = SOURCE.match(control.source)
        if match is not None and match[3]:
            numbers[f"{TYPES[match[2]]} ch {match[1]}"].append(int(match[3]))
    found = []
    for family, values in sorted(numbers.items()):
        ordered = sorted(values)
        for low, high in pairwise(ordered):
            if 1 < high - low <= GAP + 1:
                found.append(f"{family}: {list(range(low + 1, high))} missing between {low} and {high}")
    return found


def iconNames(text: str) -> set[str]:
    """The icon names `icons.ts` defines."""
    return set(ICON_ENTRY.findall(text))


def unknownIcons(controls: list[Control], names: set[str]) -> list[str]:
    return [f"{control.name}: icon {control.icon!r} is not in icons.ts (draws nothing)"
            for control in controls if control.icon and control.icon not in names]


def unslotted(controls: list[Control]) -> list[str]:
    """Controls without `index`: no feedback, and auto-map (Follow) leaves them out."""
    return [f"{control.name}: no index, so no feedback and no auto-map slot"
            for control in controls if control.kind not in FIXED and control.index is None]


def coverage(controls: list[Control], messages: list[tuple[int, ...]]) -> list[str]:
    """Note and CC sources of a probe log that the profile lacks, and profile sources the log never saw."""
    names = [sourceName(message[0], message[1]) for message in messages if len(message) == 3]
    logged = {name for name in names if name is not None}
    listed = {control.source for control in controls if control.source}
    return ([f"{source}: in the log, not in the profile" for source in sorted(logged - listed)]
            + [f"{source}: in the profile, not in the log (not probed)" for source in sorted(listed - logged)])


def unfed(controls: list[Control], feedback: str) -> list[str]:
    """A note when the driver table sends no feedback although controls have an `index`."""
    indexed = [control.name for control in controls if control.index is not None]
    if feedback == "value" or not indexed:
        return []
    return [f"feedback {feedback!r}: the index of {len(indexed)} controls only sets their auto-map slot"]
