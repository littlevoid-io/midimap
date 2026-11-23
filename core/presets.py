"""Preset files without TouchDesigner (`docs/presets.md`): the values file (`target`, `value`), what a preset captures,
and the renames the live map followed, applied to both files of a preset (`docs/renames.md`)."""
from __future__ import annotations

import math
from collections.abc import Iterable, Mapping

from littlelib.midi.surface.core.events import Write
from littlelib.midi.surface.core.params import Param
from littlelib.midi.surface.core.rows import parseMap, renamed, toCells
from littlelib.midi.surface.core.tables import DEFAULT, body

VALUE_COLUMNS: tuple[str, ...] = ("target", "value")
# Styles whose value a preset holds: a pulse or a momentary par has none to bring back.
CAPTURED = ("float", "int", "menu", "toggle")
# Whole values up to this size are written without a point.
WHOLE = 1e15


def textCells(text: str) -> list[list[str]]:
    """The cells of a tsv text."""
    return [line.split("\t") for line in text.splitlines()]


def cellsText(cells: list[list[str]]) -> str:
    """The tsv text of `cells`, one line each, ending with a newline."""
    return "".join("\t".join(line) + "\n" for line in cells)


def parseValues(text: str) -> dict[str, str]:
    """The value texts by target, in file order. Raises ValueError on a wrong header, a line without a target or a
    value, a value that is not a finite number and a target named twice."""
    values: dict[str, str] = {}
    for lineNumber, (target, value) in body(textCells(text), VALUE_COLUMNS, "values"):
        if target == DEFAULT or not _finite(value):
            raise ValueError(f"values line {lineNumber}: needs a target and a number, not {[target, value]}")
        if target in values:
            raise ValueError(f"values line {lineNumber}: target {target!r} is named twice")
        values[target] = value
    return values


def valueCells(values: Mapping[str, str]) -> list[list[str]]:
    """The values table of `values` (target to value text); `parseValues` reads its text back unchanged."""
    return [list(VALUE_COLUMNS), *([target, value] for target, value in values.items())]


def formatted(value: float) -> str:
    """A value as the values file writes it: a whole number without a point, else the shortest text that reads back
    the same value."""
    return str(int(value)) if value.is_integer() and abs(value) < WHOLE else repr(value)


def capturable(param: Param) -> bool:
    """True for a parameter whose value a preset holds."""
    return param.style in CAPTURED


def captured(targets: Iterable[str], current: Mapping[str, float], stored: Mapping[str, str]) -> dict[str, str]:
    """The values of a preset: the value in `current` of each of `targets` it holds, in order, once. A `stored` text
    that reads as the current value is kept, so a value that did not change keeps its text."""
    values: dict[str, str] = {}
    for target in targets:
        if target not in current or target in values:
            continue
        text = stored.get(target)
        values[target] = text if text is not None and float(text) == current[target] else formatted(current[target])
    return values


def writes(values: Mapping[str, str]) -> list[Write]:
    """The writes that bring the targets of `values` to their values."""
    return [Write(target, float(text)) for target, text in values.items()]


def renamedPreset(mapText: str, valuesText: str, pairs: dict[str, str]) -> tuple[str, str]:
    """Both files of a preset with the targets of `pairs` (old to new) renamed, exact full cells only; group cells
    named by a renamed owner follow. A text without a match comes back unchanged; an empty text is a missing file.
    Raises ValueError on an invalid file and on a collision: a new name already in the files that `pairs` does not
    also rename, or two targets of the values file renamed to one."""
    rows = parseMap(textCells(mapText)) if mapText else []
    values = parseValues(valuesText) if valuesText else {}
    present = {row.target for row in rows} | set(values)
    clashes = [new for old, new in pairs.items() if old in present and new in present and new not in pairs]
    moved = {pairs.get(target, target): text for target, text in values.items()}
    if clashes or len(moved) < len(values):
        raise ValueError(f"renamed targets collide: {clashes or sorted(set(pairs.values()))}")
    after = renamed(rows, pairs)
    return (mapText if after == rows else cellsText(toCells(after)),
            valuesText if list(moved) == list(values) else cellsText(valueCells(moved)))


def _finite(text: str) -> bool:
    try:
        return math.isfinite(float(text))
    except ValueError:
        return False
