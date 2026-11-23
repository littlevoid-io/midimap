"""Map table: one row binds a control to a parameter or an action. Cells left at `-` follow the parameter."""
from __future__ import annotations

import re
from collections.abc import Iterable
from typing import NamedTuple

from littlelib.midi.mapper.core.tables import DEFAULT, body, number, trimmed
from littlelib.utils.easing.easing import EASINGS

MAP_COLUMNS: tuple[str, ...] = ("control", "target", "page", "mode", "min", "max", "curve", "label", "color",
                                 "group", "pin")
# A map may lack the columns after these (a file written before a column was added).
REQUIRED = 2
# `range`: the control's position, shaped by the curve, over `min`..`max`. `toggle`: a press flips between `min` and
# `max`. `pulse`: `max` while pressed, `min` after.
MODES = ("range", "toggle", "pulse")
# A target with `:` is a parameter (`<owner>:<parameter>`); every other target is one of the actions.
PARAMETER = ":"
# Action and its default label. Any other `preset.<name>` recalls the preset `name`, labeled with it.
ACTIONS = {"page.next": "Next page", "page.previous": "Previous page", "preset.next": "Next preset",
           "preset.previous": "Previous preset", "preset.new": "New preset", "preset.save": "Save preset",
           "preset.reset": "Reset preset"}
# The pulse par of each action on the page `Actions` of the mapper COMP (`Pagenext`): a pulse runs the action, a
# drop of the par on a button binds it.
ACTION_PARS = {action.replace(".", "").capitalize(): action for action in ACTIONS}
PRESET = "preset."
COLOR = re.compile(r"[0-9a-f]{6}$")
# The `pin` cell of a pinned row.
PINNED = "1"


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
    # Name of the group the row belongs to. An operator dropped on the map is a group, named by its owner path.
    group: str | None = None
    # Pinned: on every page (no page), and no other row is live on its control; every layout skips the control.
    pin: bool = False


def isAction(target: str) -> bool:
    return PARAMETER not in target


def presetName(target: str) -> str:
    """The preset a `preset.<name>` action recalls; empty for any other target (`preset.next` too)."""
    named = isAction(target) and target.startswith(PRESET) and target not in ACTIONS
    return target.removeprefix(PRESET) if named else ""


def actionLabel(target: str) -> str:
    """The default label of an action: of `ACTIONS`, or the name of the preset it recalls."""
    return ACTIONS.get(target) or presetName(target)


def parseMap(cells: list[list[str]]) -> list[Row]:
    """Rows of the map table. Raises on a wrong header, a missing control or target, an unknown action, mode or curve,
    a bad number, page or color."""
    return [_row(lineNumber, line) for lineNumber, line in body(cells, MAP_COLUMNS, "map", REQUIRED)]


def toCells(rows: list[Row]) -> list[list[str]]:
    """The map table of `rows`; trailing default cells are left out."""
    return [list(MAP_COLUMNS)] + [trimmed(_cells(row)) for row in rows]


def renamed(rows: Iterable[Row], moved: dict[str, str]) -> list[Row]:
    """`rows` with the targets of `moved` (old to new) renamed. A group named by an owner that moved follows it."""
    owners = {old.rpartition(PARAMETER)[0]: new.rpartition(PARAMETER)[0] for old, new in moved.items()}
    targeted = [row._replace(target=moved.get(row.target, row.target)) for row in rows]
    return [row._replace(group=owners.get(row.group, row.group)) if row.group else row for row in targeted]


def pinned(rows: Iterable[Row]) -> set[str]:
    """The controls of the pinned rows of `rows`."""
    return {row.control for row in rows if row.pin}


def renumbered(page: int, moved: int, to: int) -> int:
    """The number of `page` once page `moved` took the place `to`: the pages between move one toward the place it
    left; the others keep theirs."""
    if page == moved:
        return to
    if moved < page <= to:
        return page - 1
    return page + 1 if to <= page < moved else page


def withPageMoved(rows: Iterable[Row], moved: int, to: int) -> list[Row]:
    """`rows` with page `moved` at the place `to` (`renumbered`); rows without a page stay."""
    return [row if row.page is None else row._replace(page=renumbered(row.page, moved, to)) for row in rows]


def withoutPage(rows: Iterable[Row], page: int) -> list[Row]:
    """`rows` without the rows of `page`; the rows of the pages after it move one page back."""
    kept = [row for row in rows if row.page != page]
    return [row._replace(page=row.page - 1) if row.page is not None and row.page > page else row for row in kept]


def _cells(row: Row) -> list[str]:
    numbers = [DEFAULT if value is None else number(value) for value in (row.page, row.low, row.high)]
    texts = [value or DEFAULT for value in (row.mode, row.curve, row.label, row.color, row.group)]
    pin = PINNED if row.pin else DEFAULT
    return [row.control, row.target, numbers[0], texts[0], numbers[1], numbers[2], *texts[1:], pin]


def _row(lineNumber: int, line: list[str]) -> Row:
    cells = (None if cell == DEFAULT else cell for cell in line)
    control, target, page, mode, low, high, curve, label, color, group, pin = cells
    if not control or not target:
        raise ValueError(f"map line {lineNumber}: needs a control and a target")
    if isAction(target) and not actionLabel(target):
        actions = (*ACTIONS, f"{PRESET}<name>")
        raise ValueError(f"map line {lineNumber}: target {target!r} is neither a parameter (owner:name) nor one of {actions}")
    if mode and mode not in MODES:
        raise ValueError(f"map line {lineNumber}: mode {mode!r} is not one of {MODES}")
    if curve and curve not in EASINGS:
        raise ValueError(f"map line {lineNumber}: curve {curve!r} is not one of {tuple(EASINGS)}")
    if color and not COLOR.match(color):
        raise ValueError(f"map line {lineNumber}: color {color!r} is not rrggbb")
    if pin not in (None, PINNED) or (pin and page):
        raise ValueError(f"map line {lineNumber}: pin {pin!r} is not {PINNED!r} on a row without a page")
    return Row(control, target, _page(lineNumber, page), mode, *_range(lineNumber, low, high), curve, label, color,
               group, pin == PINNED)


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
