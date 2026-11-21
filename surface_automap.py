"""Auto-map: groups that lay the parameters of a source onto free controls, page by page."""
from __future__ import annotations

import math
from typing import NamedTuple

from littlelib.midi.surface.surface_params import SWITCHES, Param
from littlelib.midi.surface.surface_profile import Control
from littlelib.midi.surface.surface_rows import Row

# Control kinds a parameter takes, in order of preference: everything but switches, and switches (toggle, pulse).
CONTINUOUS = ("encoder", "fader")
SWITCH = ("button",)


class Group(NamedTuple):
    """The auto rows of one source (in TouchDesigner: an operator). Kept in memory, not in the map."""

    key: str
    # Control and page the layout starts at. A control that takes no parameter: the first one.
    start: str = ""
    page: int = 1
    rows: tuple[Row, ...] = ()
    # Targets cleared by hand: they get no row again.
    cleared: frozenset[str] = frozenset()


def layout(groups: list[Group], offers: dict[str, list[Param]], controls: list[Control], manual: list[Row],
           packed: frozenset[str] = frozenset()) -> list[Group]:
    """`groups` laid out in order with the parameters their sources offer (by key): the rows of a group block their
    controls for the groups after it. The groups of `packed` (keys) are laid out again from their start."""
    blocked = list(manual)
    laid: list[Group] = []
    for group in groups:
        laid.append(lay(group, offers.get(group.key, []), controls, blocked, group.key in packed))
        blocked += laid[-1].rows
    return laid


def lay(group: Group, params: list[Param], controls: list[Control], blocked: list[Row], compact: bool = False) -> Group:
    """`group` with a row for each of `params` (in parameter order): switches on buttons, everything else on encoders,
    then faders, from `start` on and on the pages after. Only controls with feedback are used. A control of `blocked`
    (manual rows, rows of earlier groups) is skipped on the pages of that row; a parameter `blocked` targets or that
    was cleared gets no row. Rows the group has stay where they are and new parameters follow the last one;
    `compact` lays all of them out again from the start, in the order of their rows, which closes the gaps."""
    offered = {param.target for param in params}
    kept = [] if compact else [row for row in group.rows if row.target in offered]
    taken = [*blocked, *kept]
    skipped = {row.target for row in taken} | group.cleared
    pending = _ordered([param for param in params if param.target not in skipped], group.rows, controls)
    rows = list(kept)
    for kinds, switch in ((CONTINUOUS, False), (SWITCH, True)):
        slots = _slots(controls, kinds)
        batch = [param for param in pending if (param.style in SWITCHES) == switch]
        rows += _place(batch, slots, _origin(group, kept, slots), taken)
    return group._replace(rows=tuple(rows))


def settled(manual: list[Row], group: Group, params: list[Param], controls: list[Control]) -> list[Row]:
    """`manual` with `params` written from the start of `group` on. Rows that `manual` or the group have for them
    move there in their order, and the rows of `manual` keep their other cells; the other parameters get new rows."""
    targets = {param.target for param in params}
    old = [row for row in manual if row.target in targets]
    rest = [row for row in manual if row.target not in targets]
    laid = lay(group._replace(rows=(*group.rows, *old)), params, controls, rest, compact=True)
    first = {row.target: row for row in reversed(old)}
    return rest + [first.get(row.target, row)._replace(control=row.control, page=row.page) for row in laid.rows]


def retargeted(group: Group, moved: dict[str, str]) -> Group:
    """`group` with the targets of `moved` (old to new) renamed."""
    rows = tuple(row._replace(target=moved.get(row.target, row.target)) for row in group.rows)
    return group._replace(rows=rows, cleared=frozenset(moved.get(target, target) for target in group.cleared))


def cleared(group: Group, control: str, page: int) -> Group:
    """`group` without its rows of `control` on `page`; their targets get no row again."""
    hit = [row for row in group.rows if (row.control, row.page) == (control, page)]
    rows = tuple(row for row in group.rows if row not in hit)
    return group._replace(rows=rows, cleared=group.cleared | {row.target for row in hit})


def _slots(controls: list[Control], kinds: tuple[str, ...]) -> list[str]:
    """Controls of `kinds` with feedback: by kind, then in profile order."""
    return [control.name for kind in kinds for control in controls if control.kind == kind and control.index is not None]


def _ordered(params: list[Param], rows: tuple[Row, ...], controls: list[Control]) -> list[Param]:
    """`params` in the order of their rows (by page, then control); those without a row follow in their own order."""
    slots = _slots(controls, CONTINUOUS + SWITCH)
    rank = {row.target: (row.page or 0, slots.index(row.control) if row.control in slots else len(slots))
            for row in reversed(rows)}
    return sorted(params, key=lambda param: rank.get(param.target, (math.inf, 0)))


def _origin(group: Group, kept: list[Row], slots: list[str]) -> tuple[int, int]:
    """Page and slot the next row goes to: after the last row the group has on `slots`, else its start."""
    placed = [(row.page or group.page, slots.index(row.control)) for row in kept if row.control in slots]
    if placed:
        page, slot = max(placed)
        return page, slot + 1
    return group.page, slots.index(group.start) if group.start in slots else 0


def _place(params: list[Param], slots: list[str], origin: tuple[int, int], blocked: list[Row]) -> list[Row]:
    rows: list[Row] = []
    page, first = origin
    while len(rows) < len(params):
        used = {row.control for row in blocked if row.page in (None, page)}
        free = [slot for slot in slots[first:] if slot not in used]
        if not free and first == 0 and not _laterPages(blocked, page):
            break
        rows += [Row(slot, param.target, page) for slot, param in zip(free, params[len(rows):], strict=False)]
        page, first = page + 1, 0
    return rows


def _laterPages(blocked: list[Row], page: int) -> bool:
    """True when a row names a page after `page`: the blocked controls may differ there."""
    return any(row.page is not None and row.page > page for row in blocked)
