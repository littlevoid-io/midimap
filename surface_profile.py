"""Device profile: the controls of one controller with their kind, grid position, MIDI source and feedback index."""
from __future__ import annotations

import re
from dataclasses import dataclass

from littlelib.midi.surface.surface_tables import DEFAULT, body

PROFILE_COLUMNS: tuple[str, ...] = ("control", "kind", "row", "col", "source", "index")
KINDS = ("encoder", "fader", "button")
# A cell range `[13-20]` expands the line: `k[1-8]` with `ch16ctrl[13-20]` is eight controls.
RANGE = re.compile(r"\[(\d+)-(\d+)\]")
# MIDI In channel names: `ch16ctrl13` (controller), `ch10n37` (note).
SOURCE = re.compile(r"ch(\d+)(ctrl|n)(\d+)$")
CONTROLLER, NOTE_ON, NOTE_OFF = 0xB0, 0x90, 0x80


@dataclass(frozen=True)
class Control:
    name: str
    kind: str
    row: int
    column: int
    source: str
    # Address of the control's LED and display on the device; None: no feedback.
    index: int | None


def parseProfile(cells: list[list[str]]) -> list[Control]:
    """Controls of the profile table, in table order. Raises on a wrong header, an unknown kind, a bad number or
    source, ranges of different length in one line, or a control or source listed twice."""
    controls = [control for number, line in body(cells, PROFILE_COLUMNS, "profile") for control in _controls(number, line)]
    for label, values in (("controls", [c.name for c in controls]), ("sources", [c.source for c in controls])):
        duplicates = sorted({value for value in values if values.count(value) > 1})
        if duplicates:
            raise ValueError(f"profile: {label} listed twice {duplicates}")
    return controls


def expand(cell: str) -> list[str]:
    """`k[1-3]` -> `k1`, `k2`, `k3`; a cell without a range -> itself."""
    match = RANGE.search(cell)
    if not match:
        return [cell]
    low, high = int(match[1]), int(match[2])
    return [f"{cell[:match.start()]}{value}{cell[match.end():]}" for value in range(low, high + 1)]


def sourceName(status: int, number: int) -> str | None:
    """MIDI In channel name of a message (`ch16ctrl13`, `ch10n37`); None for other message types."""
    channel = (status & 0x0F) + 1
    kind = status & 0xF0
    if kind == CONTROLLER:
        return f"ch{channel}ctrl{number}"
    return f"ch{channel}n{number}" if kind in (NOTE_ON, NOTE_OFF) else None


def _controls(lineNumber: int, line: list[str]) -> list[Control]:
    columns = [expand(cell) for cell in line]
    count = max(len(column) for column in columns)
    if any(len(column) not in (1, count) for column in columns):
        raise ValueError(f"profile line {lineNumber}: ranges differ in length")
    spread = [column * count if len(column) == 1 else column for column in columns]
    return [_control(lineNumber, list(values)) for values in zip(*spread)]


def _control(lineNumber: int, values: list[str]) -> Control:
    name, kind, row, column, source, index = values
    if kind not in KINDS:
        raise ValueError(f"profile line {lineNumber}: kind {kind!r} is not one of {KINDS}")
    if not SOURCE.match(source):
        raise ValueError(f"profile line {lineNumber}: source {source!r} is not a MIDI In channel name")
    try:
        return Control(name, kind, int(row), int(column), source, None if index == DEFAULT else int(index))
    except ValueError:
        raise ValueError(f"profile line {lineNumber}: row / col / index {[row, column, index]} are not numbers") from None
