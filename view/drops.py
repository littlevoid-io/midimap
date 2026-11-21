"""What the screen map asks of the surface: dropped items and the edits of the protocol, as plans."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any, NamedTuple

import littlelib.td as td

if TYPE_CHECKING:
    from littlelib.midi.surface.comp.edits import Edits
    from littlelib.midi.surface.comp.plans import Plan
    from littlelib.midi.surface.core.protocol import Edit, GroupAction


class Dropped(NamedTuple):
    """Items dragged over or dropped on the panel."""

    pars: list[Par]
    sources: list[OP]


def droppedPars(item: Any) -> list[Par]:
    """The pars of a dropped item: a parameter arrives as a ParGroup. Anything else: none."""
    if isinstance(item, td.ParGroup):
        return list(item)
    return [item] if isinstance(item, td.Par) else []


def dropped(items: list[Any]) -> Dropped | None:
    """The pars and operators among `items`; None without any."""
    pars = [par for item in items for par in droppedPars(item)]
    sources = [item for item in items if isinstance(item, td.OP)]
    return Dropped(pars, sources) if pars or sources else None


def planned(edits: Edits, edit: Edit, items: Dropped | None) -> Plan | None:
    """The plan of an edit the page asks for. A `drop` is one of `items` (None: nothing is dragged)."""
    if edit["type"] == "clear":
        return edits.clear(edit["control"])
    if edit["type"] == "move":
        return edits.move(edit["source"], edit["control"], edit["insert"])
    if edit["type"] == "group":
        return regroup(edits, edit)
    return None if items is None else land(edits, items, edit["control"], edit["insert"])


def land(edits: Edits, items: Dropped, control: str, insert: bool) -> Plan | None:
    """Operators are written to the map as groups from `control` on (none: the first control), pars are bound to it."""
    if items.sources:
        return edits.group(items.sources, control)
    return edits.assign(control, items.pars, insert) if control else None


def regroup(edits: Edits, edit: GroupAction) -> Plan | None:
    """An action of a group tab: `move` (to its control), `remove`, and for the auto group `keep` (write it to the
    map)."""
    if edit["action"] == "move":
        return edits.restart(edit["control"]) if edit["auto"] else edits.regroup(edit["key"], edit["control"])
    if edit["auto"]:
        return edits.release(keep=edit["action"] == "keep")
    return edits.remove(edit["key"]) if edit["action"] == "remove" else None
