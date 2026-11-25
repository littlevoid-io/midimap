"""Auto-map: a group lays the parameters of a source onto free controls, page by page."""
from __future__ import annotations

from typing import NamedTuple

from littlelib.midi.mapper.core.params import Param
from littlelib.midi.mapper.core.profile import Control
from littlelib.midi.mapper.core.rows import (
    Row,
    pinned,
    renamed,
    renumbered,
    withoutPage,
    withPageMoved,
)
from littlelib.midi.mapper.core.spec import SWITCHES

# Control kinds a parameter takes, in order of preference: everything but switches, and switches (toggle, pulse).
CONTINUOUS = ("encoder", "fader")
SWITCH = ("button",)


class Group(NamedTuple):
    """The rows of one source (in TouchDesigner: an operator), named by `key`. The auto group is kept in memory, not
    in the map; `settled` writes a group to the map."""

    key: str
    # Control and page the layout starts at. A control that takes no parameter: the first one.
    start: str = ""
    page: int = 1
    rows: tuple[Row, ...] = ()
    # Targets cleared by hand: they get no row again.
    cleared: frozenset[str] = frozenset()


def lay(group: Group, params: list[Param], controls: list[Control], blocked: list[Row], compact: bool = False) -> Group:
    """`group` with a row for each of `params` (in parameter order): switches on buttons, everything else on encoders,
    then faders, from `start` on and on the pages after. Only controls with feedback are used. A control of `blocked`
    (the manual rows) is skipped on the pages of that row; a parameter `blocked` targets or that
    was cleared gets no row. Rows the group has stay where they are, except on a control another row pins, and new
    parameters follow the last one; `compact` lays all of them out again from the start, in parameter order: gaps
    close, and rows that were moved by hand are back in the order of `params`."""
    offered = {param.target for param in params}
    pins = pinned(row for row in blocked if row not in group.rows)
    kept = [] if compact else [row for row in group.rows if row.target in offered and row.control not in pins]
    taken = [*blocked, *kept]
    skipped = {row.target for row in taken} | group.cleared
    pending = [param for param in params if param.target not in skipped]
    rows = list(kept)
    for kinds, switch in ((CONTINUOUS, False), (SWITCH, True)):
        slots = kindSlots(controls, kinds)
        batch = [param for param in pending if (param.style in SWITCHES) == switch]
        rows += _place(batch, slots, _origin(group, kept, slots), taken)
    return group._replace(rows=tuple(rows))


def settled(manual: list[Row], group: Group, params: list[Param], controls: list[Control]) -> list[Row]:
    """`manual` with `params` written from the start of `group` on, in their order, as rows of the group (named by
    its key). Rows that `manual` or the group have for them move there and the rows of `manual` keep their other
    cells; the other parameters get new rows. Pinned rows stay, and their parameters get no row. With the
    parameters of the rows of a group, it moves that group."""
    targets = {param.target for param in params}
    old = [row for row in manual if row.target in targets and not row.pin]
    rest = [row for row in manual if row.target not in targets or row.pin]
    laid = lay(group._replace(rows=(*group.rows, *old)), params, controls, rest, compact=True)
    first = {row.target: row for row in reversed(old)}
    placed = [first.get(row.target, row)._replace(control=row.control, page=row.page) for row in laid.rows]
    return rest + [row._replace(group=group.key) for row in placed]


def gathered(manual: list[Row], key: str, params: list[Param], controls: list[Control], page: int) -> list[Row]:
    """`manual` with the group `key` laid out again in the order of `params`, where it is: everything but switches
    from the first encoder or fader the group has, switches from its first button (a row without a page counts as on
    `page`; a kind the group has no control of: from the first one of `page`). Rows that strayed are back in line."""
    rows = manual
    for kinds, switch in ((CONTINUOUS, False), (SWITCH, True)):
        slots = kindSlots(controls, kinds)
        batch = [param for param in params if (param.style in SWITCHES) == switch]
        held = [(row.page or page, slots.index(row.control)) for row in manual if row.group == key and row.control in slots]
        first, slot = min(held, default=(page, 0))
        if batch and slots:
            rows = settled(rows, Group(key, slots[slot], first), batch, controls)
    return rows


def joined(manual: list[Row], key: str, params: list[Param], controls: list[Control], page: int) -> list[Row]:
    """`manual` with a row in the group `key` for each of `params` that has no row in the map, after the last row the
    group has on the controls of its kind (none there: from the first one of `page`), in the color of its first row
    with one. `params` holds the parameters of the rows of the group too, in parameter order."""
    members = tuple(row for row in manual if row.group == key)
    color = next((row.color for row in members if row.color), None)
    laid = lay(Group(key, "", page, members), params, controls, manual)
    return manual + [row._replace(group=key, color=color) for row in laid.rows if row not in members]


def groupWithPageMoved(group: Group, moved: int, to: int) -> Group:
    """`group` with page `moved` at the place `to`: its start page and rows follow their pages."""
    return group._replace(page=renumbered(group.page, moved, to), rows=tuple(withPageMoved(group.rows, moved, to)))


def groupWithoutPage(group: Group, page: int) -> Group:
    """`group` without its rows of `page`, whose targets get no row again; the pages after it move one page back."""
    gone = {row.target for row in group.rows if row.page == page}
    rows = tuple(withoutPage(group.rows, page))
    return group._replace(page=group.page - (group.page > page), rows=rows, cleared=group.cleared | gone)


def retargeted(group: Group, moved: dict[str, str]) -> Group:
    """`group` with the targets of `moved` (old to new) renamed."""
    emptied = frozenset(moved.get(target, target) for target in group.cleared)
    return group._replace(rows=tuple(renamed(group.rows, moved)), cleared=emptied)


def cleared(group: Group, control: str, page: int | None) -> Group:
    """`group` without its rows of `control` on `page` (None: on every page); their targets get no row again."""
    hit = [row for row in group.rows if row.control == control and page in (None, row.page)]
    rows = tuple(row for row in group.rows if row not in hit)
    return group._replace(rows=rows, cleared=group.cleared | {row.target for row in hit})


def kindSlots(controls: list[Control], kinds: tuple[str, ...]) -> list[str]:
    """Controls of `kinds` with feedback: by kind, then in profile order."""
    return [control.name for kind in kinds for control in controls if control.kind == kind and control.index is not None]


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
