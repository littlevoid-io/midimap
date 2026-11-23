"""The groups a pin would refuse, for the pin button of the panel: judged by the plan of the pin itself
(`Pins.group`)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.mapper.core.pins import pinnedGroups

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.protocol import Target
    from littlelib.midi.mapper.mapper import MapperExt


def unpinnable(mapper: MapperExt) -> list[Target]:
    """The groups of the map that are not pinned and whose pin does not fit."""
    rows = mapper.Map.rows
    names = dict.fromkeys(row.group for row in rows if row.group)
    loose = [name for name in names if name not in pinnedGroups(rows)]
    return [{"kind": "group", "name": name} for name in loose if mapper.Pins.group(name, True).note]
