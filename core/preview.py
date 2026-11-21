"""Preview of an edit: what it changes on a page."""
from __future__ import annotations

from littlelib.midi.surface.core.params import tint
from littlelib.midi.surface.core.protocol import Change
from littlelib.midi.surface.core.rows import Row

# Live rows of a page as (row, auto), as `pages.layered` gives them.
Live = list[tuple[Row, bool]]


def changes(before: Live, after: Live) -> list[Change]:
    """The controls whose first live row has another target in `after` than in `before`: those with a binding, in the
    order of `after`, then those left without one. A binding is `replaced` where it takes the control of a target
    that leaves the page; else it is `moved` when its target was on the page, and `added` when not."""
    old, new = _first(before), _first(after)
    was, stays = ({row.target for row, _ in rows.values()} for rows in (old, new))
    found = []
    for control, (row, auto) in new.items():
        if control in old and old[control][0].target == row.target:
            continue
        lost = control in old and old[control][0].target not in stays
        kind = "replaced" if lost else "moved" if row.target in was else "added"
        found.append(Change(control=control, kind=kind, target=row.target, color=tint(row.color, auto), auto=auto))
    return found + [Change(control=control, kind="removed", target=row.target, color=tint(row.color, auto), auto=auto)
                    for control, (row, auto) in old.items() if control not in new]


def _first(live: Live) -> dict[str, tuple[Row, bool]]:
    """The first row of each control."""
    first: dict[str, tuple[Row, bool]] = {}
    for row, auto in live:
        first.setdefault(row.control, (row, auto))
    return first
