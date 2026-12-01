"""Edits of the map rows: binding targets to controls (drop), moving, clearing, coloring, curving and grouping
bindings."""
from __future__ import annotations

from collections.abc import Collection, Sequence
from itertools import count

from midimap.core.actions import isAction
from midimap.core.pages import onPage
from midimap.core.profile import Control
from midimap.core.rows import COLOR, Row, pinned
from midimap.core.spec import CURVES, LINEAR


def span(controls: list[Control], start: str, count: int, pins: Collection[str] = ()) -> list[str]:
    """Up to `count` control names: `start`, then the controls of its kind after it in profile order, without the
    pinned controls of `pins` (none when `start` is one)."""
    names = [control.name for control in controls]
    if start not in names or start in pins:
        return []
    first = names.index(start)
    after = [control.name for control in controls[first:] if control.kind == controls[first].kind]
    return [name for name in after if name not in pins][:count]


def assign(rows: list[Row], controls: list[Control], start: str, targets: list[str], page: int) -> list[Row]:
    """`rows` with `targets` bound on `page` to `start` and the controls of its kind after it. The new rows replace
    the rows of `page` that use these controls or targets; rows without a page stay (a page row covers them). A
    target that has a row on `page` keeps the cells of that row (color, group, range). Pinned controls are skipped;
    targets beyond the last control are left out."""
    placed = dict(zip(span(controls, start, len(targets), pinned(rows)), targets, strict=False))
    used = set(placed.values())
    kept = [row for row in rows if row.page != page or (row.control not in placed and row.target not in used)]
    held = {row.target: row for row in rows if row.page == page}
    return kept + [held.get(target, Row(control, target, page))._replace(control=control) for control, target in placed.items()]


def live(rows: list[Row], control: str, page: int) -> list[Row]:
    """The live rows of `control` on `page`: its rows of that page, or else its every-page rows."""
    return [row for row in onPage(rows, page) if row.control == control]


def clear(rows: list[Row], control: str, page: int) -> list[Row]:
    """`rows` without the live rows of `control` on `page`."""
    gone = live(rows, control, page)
    return [row for row in rows if row not in gone]


def colored(rows: list[Row], picked: list[Row], color: str) -> list[Row]:
    """`rows` with the color of the rows of `picked` set to `color` (`rrggbb`; empty: the default color). Raises
    ValueError on anything else."""
    if color and not COLOR.match(color):
        raise ValueError(f"color {color!r} is not rrggbb")
    return [row._replace(color=color or None) if row in picked else row for row in rows]


def curved(rows: list[Row], picked: list[Row], curve: str) -> list[Row]:
    """`rows` with the curve of the parameter rows of `picked` set to `curve` (a name of `CURVES`; `Linear.None`:
    the default, an empty cell). Action rows have no curve. Raises ValueError on another name."""
    if curve not in CURVES:
        raise ValueError(f"curve {curve!r} is not one of {tuple(CURVES)}")
    cell = None if curve == LINEAR else curve
    return [row._replace(curve=cell) if row in picked and not isAction(row.target) else row for row in rows]


def packed(controls: list[Control], sources: Collection[str], start: str, pins: Collection[str] = ()) -> dict[str, str]:
    """The moves (control to control) that take the controls of `sources`, in profile order, to `start` and the
    controls of its kind after it, without gaps and without the controls of `pins`, which stay. Sources beyond the
    last control stay; so does one that is in place."""
    order = [control.name for control in controls if control.name in sources and control.name not in pins]
    moves = zip(order, span(controls, start, len(order), pins), strict=False)
    return {source: control for source, control in moves if source != control}


def grouped(rows: list[Row], picked: list[Row], group: str | None) -> list[Row]:
    """`rows` with the rows of `picked` in `group` (None: in no group)."""
    return [row._replace(group=group) if row in picked else row for row in rows]


def joined(rows: list[Row], picked: list[Row]) -> list[Row] | None:
    """`rows` with the rows of `picked` in no group in the one group the others of `picked` are in, in the color of
    its first row with one. None when `picked` has no row in no group, or rows of no group or of several."""
    names = {row.group for row in picked if row.group}
    loose = [row for row in picked if not row.group]
    if len(names) != 1 or not loose:
        return None
    name = names.pop()
    color = next((row.color for row in rows if row.group == name and row.color), None)
    return [row._replace(group=name, color=color or row.color) if row in loose else row for row in rows]


def unused(rows: list[Row], stem: str = "group") -> str:
    """A group name no row has: `stem` with the lowest number from 1."""
    names = {row.group for row in rows}
    return next(name for number in count(1) if (name := f"{stem}{number}") not in names)


def shifted(controls: list[Control], bound: set[str], start: str, count: int,
            pins: Collection[str] = ()) -> dict[str, str] | None:
    """The moves (control to control) that free `count` controls from `start` on: each bound control in the way goes
    to the next control of the kind that is left, and so do the bound controls it lands on. The controls of `pins`
    are skipped. None when the kind has no room for them, or `start` is pinned."""
    if start in pins:
        return None
    names = span(controls, start, len(controls), pins)
    moves: dict[str, str] = {}
    free = count
    for index, name in enumerate(names):
        if name not in bound:
            continue
        if index >= free:
            break
        if free >= len(names):
            return None
        moves[name] = names[free]
        free += 1
    return moves


def remapped(rows: Sequence[Row], moves: dict[str, str], page: int) -> list[Row]:
    """`rows` with the live rows of `page` on a control of `moves` (control to control) moved, all at once. Pinned
    rows stay."""
    live = [row for row in onPage(list(rows), page) if row.control in moves and not row.pin]
    return [row._replace(control=moves[row.control]) if row in live else row for row in rows]
