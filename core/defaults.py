"""Default bindings: a control of the profile can name a target (column `default`). A new map binds it on every page;
`Restore default` of the screen map binds it again."""
from __future__ import annotations

from collections.abc import Iterable

from littlelib.midi.surface.core.profile import Control
from littlelib.midi.surface.core.rows import Row


def defaults(controls: Iterable[Control]) -> list[Row]:
    """The rows of a new map: one row on every page per control that has a default."""
    return [Row(control.name, control.default) for control in controls if control.default]


def restored(rows: list[Row], controls: Iterable[Control], names: Iterable[str]) -> list[Row]:
    """`rows` with each control of `names` that has a default bound to it on every page, in place of its rows. A
    control at its default and a pinned control keep their rows."""
    picked = set(names)
    wanted = [row for row in defaults(controls) if row.control in picked and not _kept(rows, row)]
    changed = {row.control for row in wanted}
    return [row for row in rows if row.control not in changed] + wanted


def _kept(rows: list[Row], default: Row) -> bool:
    """True when the control of `default` is pinned, or at its default: one row, `default` but for label, color and
    group."""
    own = [row for row in rows if row.control == default.control]
    return any(row.pin for row in own) or [row._replace(label=None, color=None, group=None) for row in own] == [default]
