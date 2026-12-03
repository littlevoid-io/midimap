"""Pins: rows that keep their controls on every page. A pinned row has no page, no other row is live on its control
(`pages.onPage`) and every layout skips the control. Pinning moves the rows in the way to free controls."""
from __future__ import annotations

from midimap.core.pages import onPage, pageCount
from midimap.core.profile import Control
from midimap.core.rows import Row, pinned
from midimap.core.slots import CONTINUOUS, SWITCH, kindSlots

# Why a pin is refused: the note of its plan.
TOO_LARGE = "Too large to pin: a page has fewer free controls of its kind"
NO_ROOM = "No remaining space left to pin"
# The kinds a row can move between: encoders and faders, buttons.
KINDS = (CONTINUOUS, SWITCH)


def pinnedGroups(rows: list[Row]) -> set[str]:
    """The groups whose rows are all pinned."""
    loose = {row.group for row in rows if not row.pin}
    return {row.group for row in rows if row.group and row.group not in loose}


def pin(rows: list[Row], picked: list[Row], controls: list[Control], order: list[str], page: int) -> list[Row] | str:
    """`rows` with `picked` pinned, one row per target: on their controls, or laid out once (`consolidated`) where
    two of them share a control across pages or one is on a control another row pins. The rows in the way move
    (`displaced`). The reason when it does not fit (`TOO_LARGE`, `NO_ROOM`)."""
    others = [row for row in rows if row not in picked]
    pins = pinned(others)
    fixed = _kept(picked, pins)
    if fixed is None:
        fixed = consolidated(picked, controls, order, pins, page)
    if fixed is None:
        return TOO_LARGE
    targets = {row.target for row in fixed.values()}
    swapped = [fixed.get(row, row) for row in rows if row in fixed or row not in picked or row.target not in targets]
    moved = displaced(swapped, controls, pins | {row.control for row in fixed.values()})
    return NO_ROOM if moved is None else moved


def adopted(before: list[Row], after: list[Row], controls: list[Control], page: int) -> list[Row] | None:
    """`after` with its rows that `before` lacks and that are in a group pinned in `before` pinned too: they joined
    it. `after` without any; None when they do not fit."""
    groups = pinnedGroups(before)
    picked = [row for row in after if row not in before and row.group in groups]
    result = pin(after, picked, controls, [], page) if picked else after
    return None if isinstance(result, str) else result


def unpinned(rows: list[Row], picked: list[Row], page: int) -> list[Row]:
    """`rows` with the pinned rows of `picked` on `page` only."""
    return [row._replace(page=page, pin=False) if row.pin and row in picked else row for row in rows]


def consolidated(picked: list[Row], controls: list[Control], order: list[str], pins: set[str],
                 page: int) -> dict[Row, Row] | None:
    """The rows of `picked` (by row), one per target in the order of `order` (targets it lacks follow), pinned on
    one set of controls of their kind: from the first control they have on their earliest page (a row without a
    page counts as on `page`), or from the first free one when the rest of the kind is too short. The controls of
    `pins` are skipped. None when a kind has fewer free controls than rows."""
    rank = {target: index for index, target in enumerate(order)}
    rows = sorted(_firsts(picked), key=lambda row: rank.get(row.target, len(rank)))
    kinds = {control.name: control.kind for control in controls}
    fixed: dict[Row, Row] = {}
    for kind in KINDS:
        batch = [row for row in rows if kinds.get(row.control) in kind]
        spots = _spots(batch, kindSlots(controls, kind), pins, page)
        if spots is None:
            return None
        fixed |= {row: row._replace(control=spot, page=None, pin=True) for row, spot in zip(batch, spots, strict=True)}
    return fixed


def displaced(rows: list[Row], controls: list[Control], pins: set[str]) -> list[Row] | None:
    """`rows` with the rows that are not pinned on the controls of `pins` moved to free controls of their kind on
    their page (`_room`). A row of a group that finds none takes the rows its group has on that page along to the
    next page with room for all of them (a new page after the last one); a row without a group goes alone. A row
    without a page needs a control that is free on every page. None when a row finds no room."""
    for row in [row for row in rows if not row.pin and row.control in pins]:
        if row not in rows:
            continue
        members = [other for other in rows
                   if row.group and not other.pin and (other.group, other.page) == (row.group, row.page)]
        moved = _moved(rows, members or [row], pins, controls)
        if moved is None:
            return None
        rows = moved
    return rows


def _moved(rows: list[Row], members: list[Row], pins: set[str], controls: list[Control]) -> list[Row] | None:
    """`rows` with the rows of `members` on `pins` moved on their page, or else all of `members` to a later one."""
    out = [row for row in members if row.control in pins]
    page = members[0].page
    placed = _room([row for row in rows if row not in out], out, controls, pins, page)
    if placed is None and page is not None:
        rest = [row for row in rows if row not in members]
        pages = range(page + 1, pageCount(rows) + 2)
        placed = next((found for later in pages if (found := _room(rest, members, controls, pins, later)) is not None), None)
    return None if placed is None else [placed.get(row, row) for row in rows]


def _room(rows: list[Row], moving: list[Row], controls: list[Control], pins: set[str],
          page: int | None) -> dict[Row, Row] | None:
    """`moving` (by row) on free controls of their kind on `page` (None: free on every page), in profile order, each
    on the first one at or after its control, else on the first one. None when one finds none."""
    used = pins | {row.control for row in (rows if page is None else onPage(rows, page))}
    kinds = {control.name: control.kind for control in controls}
    order = {control.name: index for index, control in enumerate(controls)}
    placed: dict[Row, Row] = {}
    for row in sorted(moving, key=lambda row: order.get(row.control, len(order))):
        slots = next((kindSlots(controls, kind) for kind in KINDS if kinds.get(row.control) in kind), [])
        free = [slot for slot in slots if slot not in used]
        own = slots.index(row.control) if row.control in slots else 0
        spot = next((slot for slot in free if slots.index(slot) >= own), next(iter(free), None))
        if spot is None:
            return None
        used.add(spot)
        placed[row] = row._replace(control=spot, page=page)
    return placed


def _spots(batch: list[Row], slots: list[str], pins: set[str], page: int) -> list[str] | None:
    """Free controls of `slots` for `batch`: from the first one it has on its earliest page on, else from the first
    one. None when there are fewer than its rows."""
    free = [slot for slot in slots if slot not in pins]
    held = [(row.page or page, slots.index(row.control)) for row in batch if row.control in slots]
    start = min(held, default=(page, 0))[1]
    later = [slot for slot in free if slots.index(slot) >= start]
    spots = later if len(later) >= len(batch) else free
    return spots[:len(batch)] if len(spots) >= len(batch) else None


def _firsts(rows: list[Row]) -> list[Row]:
    """The first row of each target."""
    first: dict[str, Row] = {}
    for row in rows:
        first.setdefault(row.target, row)
    return list(first.values())


def _kept(picked: list[Row], pins: set[str]) -> dict[Row, Row] | None:
    """`picked` (by row), one per target, pinned on their own controls; None when two targets share a control across
    pages or one is on a control of `pins`. One target on one control on several pages shares nothing."""
    targets: dict[str, set[str]] = {}
    for row in picked:
        targets.setdefault(row.control, set()).add(row.target)
    if pins & targets.keys() or any(len(held) > 1 for held in targets.values()):
        return None
    return {row: row._replace(page=None, pin=True) for row in _firsts(picked)}
