"""The groups a pin would refuse, for the pin button of the screen map: judged by the plan of the pin itself
(`Pins.group`)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.surface.core.pins import pinnedGroups

if TYPE_CHECKING:
    from littlelib.midi.surface.core.protocol import Target
    from littlelib.midi.surface.surface import SurfaceExt


def unpinnable(surface: SurfaceExt) -> list[Target]:
    """The groups of the map that are not pinned and whose pin does not fit."""
    rows = surface.Map.rows
    names = dict.fromkeys(row.group for row in rows if row.group)
    loose = [name for name in names if name not in pinnedGroups(rows)]
    return [{"kind": "group", "name": name} for name in loose if surface.Pins.group(name, True).note]
