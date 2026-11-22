"""The groups a sort would change, for the sort button of the screen map: judged by the plans of the sort itself
(`Groups.sort`, `Groups.resort`), so the order is the one sort lays out."""
from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from littlelib.midi.surface.comp.plans import Plan
    from littlelib.midi.surface.core.protocol import Target
    from littlelib.midi.surface.surface import SurfaceExt


def unsorted(surface: SurfaceExt) -> list[Target]:
    """The groups of the map, then the auto group, whose sort would change a row."""
    names = dict.fromkeys(row.group for row in surface.Map.rows if row.group)
    found: list[Target] = [{"kind": "group", "name": name} for name in names if alters(surface.Groups.sort(name))]
    group = surface.Map.auto.group
    if group is not None and alters(surface.Groups.resort()):
        found.append({"kind": "auto", "name": group.key})
    return found


def alters(planned: Plan) -> bool:
    """True when `planned` changes the rows of the map or of the auto group; the same rows in another order are no
    change."""
    (rows, (group, _)), (after, (laid, _)) = planned.before, planned.after
    before = () if group is None else group.rows
    return Counter(rows) != Counter(after) or Counter(before) != Counter(() if laid is None else laid.rows)
