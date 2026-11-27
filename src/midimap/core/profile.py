"""Device profile: the controls of one controller with their kind, grid position, MIDI source and feedback index, the
panel layout (spans, joined shapes, legends, icons, widths), defaults per layer and the encoding of an encoder. Fixed
kinds are drawn, not bound."""
from __future__ import annotations

import re
from dataclasses import dataclass

from midimap.core.actions import actionLabel, isAction, layerCell
from midimap.core.spec import ACTIONS
from midimap.core.tables import DEFAULT, body, expand

PROFILE_COLUMNS: tuple[str, ...] = ("control", "kind", "row", "col", "source", "index", "width", "height", "join",
                                    "legend", "icon", "size", "default", "encoding")
# The columns every profile has; the layout columns after them are optional.
REQUIRED = 6
KINDS = ("encoder", "fader", "button")
# `display`: the device screen, which shows the page; `fixed`: a part of the device without a control message;
# `space`: an empty place, drawn as nothing (a control joined before it reaches to it, as to a narrow control).
FIXED = ("display", "fixed", "space")
# Encoders send positions (`absolute`) or ticks: `offset` 64 + ticks, `twos` two's complement (127 = -1), `signed`
# bit 6 set for down (65 = -1).
ABSOLUTE = "absolute"
ENCODINGS = (ABSOLUTE, "offset", "twos", "signed")
# MIDI In channel names: `ch16ctrl13` (controller), `ch10n37` (note), `ch1pitch` (pitch bend, without a number).
SOURCE = re.compile(r"ch(\d+)(ctrl|n|pitch)(\d*)$")
PITCH = "pitch"
CONTROLLER, NOTE_ON, NOTE_OFF, PITCH_BEND = 0xB0, 0x90, 0x80, 0xE0
STATUSES = {"ctrl": CONTROLLER, "n": NOTE_ON, PITCH: PITCH_BEND}
# Between the layer and the target of a default on a layer: `2=page.first`, `shift=page.first`.
LAYERED = "="


@dataclass(frozen=True)
class Control:
    name: str
    kind: str
    row: int
    column: int
    # MIDI In channel name; empty for a fixed kind.
    source: str
    # Address of the control's LED and display on the device; None: no feedback.
    index: int | None
    # Grid cells the control spans to the right and down.
    width: int = 1
    height: int = 1
    # Controls with the same join form one body on the map (a split button, a row of buttons); empty: none.
    join: str = ""
    # Printed on the device: a text, and an icon name of `web/src/icons.ts`.
    legend: str = ""
    icon: str = ""
    # Width on the map in px when it is narrower than its grid cells (a square button); 0: its cells.
    size: int = 0
    # Default bindings (`core/defaults.py`) as (layer, target): 1 the base layer, `SHIFTED` a Shift binding.
    defaults: tuple[tuple[int, str], ...] = ()
    # One of `ENCODINGS` for an encoder whose message differs from the driver's; empty: the driver's.
    encoding: str = ""


def parseProfile(cells: list[list[str]]) -> list[Control]:
    """Rows of the profile table, in table order. Raises on a wrong header, an unknown kind, a bad number, source or
    encoding, ranges of different length in one line, or a control or source listed twice."""
    lines = body(cells, PROFILE_COLUMNS, "profile", REQUIRED)
    controls = [control for number, line in lines for control in _controls(number, line)]
    sources = [control.source for control in controls if control.source]
    for label, values in (("controls", [c.name for c in controls]), ("sources", sources)):
        duplicates = sorted({value for value in values if values.count(value) > 1})
        if duplicates:
            raise ValueError(f"profile: {label} listed twice {duplicates}")
    return controls


def bindable(profile: list[Control]) -> list[Control]:
    """The controls of a profile that take bindings: every row but those of a fixed kind."""
    return [control for control in profile if control.kind in KINDS]


def sourceName(status: int, number: int) -> str | None:
    """MIDI In channel name of a message (`ch16ctrl13`, `ch10n37`, `ch1pitch`); None for other message types."""
    kinds = {CONTROLLER: f"ctrl{number}", NOTE_ON: f"n{number}", NOTE_OFF: f"n{number}", PITCH_BEND: PITCH}
    kind = kinds.get(status & 0xF0)
    return None if kind is None else f"ch{(status & 0x0F) + 1}{kind}"


def sourceStatus(source: str) -> int:
    """Status byte of a MIDI In channel name: a controller, a note on or a pitch bend (`ch16ctrl13` -> `BF`)."""
    match = SOURCE.match(source)
    if match is None:
        raise ValueError(f"source {source!r} is not a MIDI In channel name")
    return STATUSES[match[2]] | (int(match[1]) - 1)


def _controls(lineNumber: int, line: list[str]) -> list[Control]:
    columns = [expand(cell) for cell in line]
    count = max(len(column) for column in columns)
    if any(len(column) not in (1, count) for column in columns):
        raise ValueError(f"profile line {lineNumber}: ranges differ in length")
    spread = [column * count if len(column) == 1 else column for column in columns]
    return [_control(lineNumber, list(values)) for values in zip(*spread)]


def _control(lineNumber: int, values: list[str]) -> Control:
    name, kind, _, _, source, _, _, _, join, legend, icon, _, default, encoding = values
    if kind not in KINDS + FIXED:
        raise ValueError(f"profile line {lineNumber}: kind {kind!r} is not one of {KINDS + FIXED}")
    fixed = kind in FIXED
    if fixed != (source == DEFAULT) or not (fixed or _isSource(source)):
        rule = "is `-` for a fixed kind, else a MIDI In channel name (channel 1-16, number 0-127; `pitch` none)"
        raise ValueError(f"profile line {lineNumber}: source {source!r}: a source {rule}")
    if fixed and default != DEFAULT:
        raise ValueError(f"profile line {lineNumber}: default {default!r}: a fixed kind has none (`-`)")
    if encoding != DEFAULT and (kind != "encoder" or encoding not in ENCODINGS):
        raise ValueError(f"profile line {lineNumber}: encoding {encoding!r}: an encoder's, one of {ENCODINGS}")
    row, column, index, width, height, size = _numbers(lineNumber, values)
    join, legend, icon, encoding = (value if value != DEFAULT else "" for value in (join, legend, icon, encoding))
    return Control(name, kind, row, column, "" if fixed else source, index, width, height, join, legend, icon, size,
                   _defaults(lineNumber, default), encoding)


def _defaults(lineNumber: int, cell: str) -> tuple[tuple[int, str], ...]:
    """The defaults of a `default` cell: entries separated by spaces, `<target>` on layer 1, `<n>=<target>` on layer
    `n`, `shift=<target>` a Shift binding (`SHIFTED`). Raises on a wrong layer or target, a layer twice."""
    entries = [] if cell == DEFAULT else [entry.rpartition(LAYERED) for entry in cell.split()]
    pairs = tuple((layerCell(layer) if layer else 1, target) for layer, _, target in entries)
    wrong = [target for layer, target in pairs if layer < 0 or (isAction(target) and not actionLabel(target))]
    if wrong:
        rule = "on a layer from 1 or shift (`shift=page.first`), a parameter (owner:name) or one of"
        raise ValueError(f"profile line {lineNumber}: default {wrong[0]!r} is not {rule} {tuple(ACTIONS)}")
    if len({layer for layer, _ in pairs}) < len(pairs):
        raise ValueError(f"profile line {lineNumber}: default {cell!r} names a layer twice")
    return pairs


def _isSource(source: str) -> bool:
    match = SOURCE.match(source)
    if match is None or not 1 <= int(match[1]) <= 16:
        return False
    return match[3] == "" if match[2] == PITCH else match[3] != "" and int(match[3]) <= 127


def _numbers(lineNumber: int, values: list[str]) -> tuple[int, int, int | None, int, int, int]:
    """Row, column, index (None: `-`), width and height (1: `-`) and size (0: `-`) of a line."""
    row, column, index, width, height, size = values[2], values[3], values[5], values[6], values[7], values[11]
    try:
        spans = [1 if value == DEFAULT else int(value) for value in (width, height)]
        natural = 0 if size == DEFAULT else int(size)
        return int(row), int(column), None if index == DEFAULT else int(index), spans[0], spans[1], natural
    except ValueError:
        raise ValueError(f"profile line {lineNumber}: row / col / index / width / height / size "
                         f"{[row, column, index, width, height, size]} are not numbers") from None
