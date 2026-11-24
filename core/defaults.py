"""Default bindings: a control of the profile can name a target per layer (column `default`). A new map binds each on
every page of its layer; `Restore default` of the panel binds those of the layer shown again."""
from __future__ import annotations

from collections.abc import Iterable

from littlelib.midi.mapper.core.profile import Control
from littlelib.midi.mapper.core.rows import Row


def defaults(controls: Iterable[Control]) -> list[Row]:
    """The rows of a new map: one row on every page of its layer per default of a control."""
    return [Row(control.name, target, layer=layer) for control in controls for layer, target in control.defaults]


def restored(rows: list[Row], controls: Iterable[Control], names: Iterable[str], layer: str = "") -> list[Row]:
    """`rows` (of one layer, without their layer cell) with each control of `names` that has a default on `layer`
    bound to it on every page, in place of its rows. A control at its default and a pinned control keep their rows."""
    picked = set(names)
    own = [row._replace(layer="") for row in defaults(controls) if row.layer == layer and row.control in picked]
    wanted = [row for row in own if not _kept(rows, row)]
    changed = {row.control for row in wanted}
    return [row for row in rows if row.control not in changed] + wanted


def _kept(rows: list[Row], default: Row) -> bool:
    """True when the control of `default` is pinned, or at its default: one row, `default` but for label, color and
    group."""
    own = [row for row in rows if row.control == default.control]
    return any(row.pin for row in own) or [row._replace(label=None, color=None, group=None) for row in own] == [default]
