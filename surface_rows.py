"""Map table: one row binds a control to a parameter or an action. Cells left at `-` follow the parameter."""
from __future__ import annotations

import re
from typing import NamedTuple

from littlelib.midi.surface.surface_tables import DEFAULT, body, number, trimmed
from littlelib.utils.easing.easing import EASINGS

MAP_COLUMNS: tuple[str, ...] = ("control", "target", "page", "mode", "min", "max", "curve", "label", "color")
# `range`: the control's position, shaped by the curve, over `min`..`max`. `toggle`: a press flips between `min` and
# `max`. `pulse`: `max` while pressed, `min` after.
MODES = ("range", "toggle", "pulse")
# A target with `:` is a parameter (`<owner>:<parameter>`); every other target is one of the actions.
PARAMETER = ":"
# Action and its default label.
ACTIONS = {"page.next": "Next page", "page.previous": "Previous page"}
COLOR = re.compile(r"[0-9a-f]{6}$")


class Row(NamedTuple):
    control: str
    target: str
    # None: the row is on every page.
    page: int | None = None
    mode: str | None = None
    low: float | None = None
    high: float | None = None
    curve: str | None = None
    label: str | None = None
    # `rrggbb`
    color: str | None = None


def isAction(target: str) -> bool:
    return PARAMETER not in target


def parseMap(cells: list[list[str]]) -> list[Row]:
    """Rows of the map table. Raises on a wrong header, a missing control or target, an unknown action, mode or curve,
    a bad number, page or color."""
    return [_row(lineNumber, line) for lineNumber, line in body(cells, MAP_COLUMNS, "map")]


def toCells(rows: list[Row]) -> list[list[str]]:
    """The map table of `rows`; trailing default cells are left out."""
    return [list(MAP_COLUMNS)] + [trimmed(_cells(row)) for row in rows]


def _cells(row: Row) -> list[str]:
    numbers = [DEFAULT if value is None else number(value) for value in (row.page, row.low, row.high)]
    texts = [value or DEFAULT for value in (row.mode, row.curve, row.label, row.color)]
    return [row.control, row.target, numbers[0], texts[0], numbers[1], numbers[2], *texts[1:]]


def _row(lineNumber: int, line: list[str]) -> Row:
    control, target, page, mode, low, high, curve, label, color = (None if cell == DEFAULT else cell for cell in line)
    if not control or not target:
        raise ValueError(f"map line {lineNumber}: needs a control and a target")
    if isAction(target) and target not in ACTIONS:
        raise ValueError(f"map line {lineNumber}: target {target!r} is neither a parameter (owner:name) nor one of {tuple(ACTIONS)}")
    if mode and mode not in MODES:
        raise ValueError(f"map line {lineNumber}: mode {mode!r} is not one of {MODES}")
    if curve and curve not in EASINGS:
        raise ValueError(f"map line {lineNumber}: curve {curve!r} is not one of {tuple(EASINGS)}")
    if color and not COLOR.match(color):
        raise ValueError(f"map line {lineNumber}: color {color!r} is not rrggbb")
    return Row(control, target, _page(lineNumber, page), mode, *_range(lineNumber, low, high), curve, label, color)


def _page(lineNumber: int, page: str | None) -> int | None:
    if page is None:
        return None
    if not page.isdigit() or int(page) < 1:
        raise ValueError(f"map line {lineNumber}: page {page!r} is not a number from 1")
    return int(page)


def _range(lineNumber: int, low: str | None, high: str | None) -> tuple[float | None, float | None]:
    try:
        return (None if low is None else float(low)), (None if high is None else float(high))
    except ValueError:
        raise ValueError(f"map line {lineNumber}: min / max {[low, high]} are not numbers") from None
