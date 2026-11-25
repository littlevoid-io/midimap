"""What a button of the panel would change, for the `bindings` message: the groups a sort would change, the controls a
restore would change and the groups a pin would refuse. Each is judged by the plan of the edit itself (`Groups.sort`,
`Groups.resort`, `Edits.restore`, `Pins.group`), so the order is the one the edit lays out."""
from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from littlelib.midi.mapper.core.pins import pinnedGroups

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.host import Host
    from littlelib.midi.mapper.core.plans import Plan
    from littlelib.midi.mapper.core.protocol import Target


def unsorted(host: Host) -> list[Target]:
    """The groups of the map, then the auto group, whose sort would change a row."""
    names = dict.fromkeys(row.group for row in host.map.rows if row.group)
    found: list[Target] = [{"kind": "group", "name": name} for name in names if alters(host.groups.sort(name))]
    group = host.map.auto.group
    if group is not None and alters(host.groups.resort()):
        found.append({"kind": "auto", "name": group.key})
    return found


def alters(planned: Plan) -> bool:
    """True when `planned` changes the rows of the map or of the auto group; the same rows in another order are no
    change."""
    (rows, (group, _)), (after, (laid, _)) = planned.before, planned.after
    before = () if group is None else group.rows
    return Counter(rows) != Counter(after) or Counter(before) != Counter(() if laid is None else laid.rows)


def restorable(host: Host) -> list[str]:
    """The controls with a default binding (profile) on the layer shown whose restore would change a row, in profile
    order."""
    layer = host.map.layer()
    defaulted = [control.name for control in host.map.controls if layer in dict(control.defaults)]
    return [name for name in defaulted if alters(host.edits.restore([name]))]


def unpinnable(host: Host) -> list[Target]:
    """The groups of the map that are not pinned and whose pin does not fit."""
    rows = host.map.rows
    names = dict.fromkeys(row.group for row in rows if row.group)
    loose = [name for name in names if name not in pinnedGroups(rows)]
    return [{"kind": "group", "name": name} for name in loose if host.pins.group(name, True).note]
