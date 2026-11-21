"""What the screen map asks of the surface: dropped items and the edits of the protocol, as plans of `Edits`
(bindings) and `Groups`."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any, NamedTuple

import littlelib.td as td

if TYPE_CHECKING:
    from littlelib.midi.surface.comp.plans import Plan
    from littlelib.midi.surface.core.protocol import Act, Edit, Update
    from littlelib.midi.surface.surface import SurfaceExt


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


def planned(surface: SurfaceExt, edit: Edit, items: Dropped | None) -> Plan | None:
    """The plan of an edit the page asks for. A `drop` is one of `items` (None: nothing is dragged)."""
    if edit["type"] == "act":
        return acted(surface, edit)
    if edit["type"] == "update":
        return updated(surface, edit)
    return None if items is None else land(surface, items, edit["control"], edit["insert"])


def land(surface: SurfaceExt, items: Dropped, control: str, insert: bool) -> Plan | None:
    """Operators are written to the map as groups from `control` on (none: the first control), pars are bound to it."""
    if items.sources:
        return surface.Groups.add(items.sources, control)
    return surface.Edits.assign(control, items.pars, insert) if control else None


def acted(surface: SurfaceExt, edit: Act) -> Plan | None:
    """An action on a binding, a group of the map or the auto group; None where the target has no such action."""
    kind, name, action = edit["target"]["kind"], edit["target"]["name"], edit["action"]
    if action == "move":
        return moved(surface, edit)
    if kind == "control":
        return surface.Edits.clear(name) if action == "remove" else None
    if kind == "auto":
        return surface.Groups.resort() if action == "sort" else surface.Groups.release(keep=action == "keep")
    if action == "sort":
        return surface.Groups.sort(name)
    return surface.Groups.remove(name) if action == "remove" else None


def moved(surface: SurfaceExt, edit: Act) -> Plan | None:
    """A move of the target of `edit` to its control; None without one."""
    kind, name, control = edit["target"]["kind"], edit["target"]["name"], edit["control"]
    if not control:
        return None
    if kind == "control":
        return surface.Edits.move(name, control, edit["insert"])
    return surface.Groups.restart(control) if kind == "auto" else surface.Groups.move(name, control)


def updated(surface: SurfaceExt, edit: Update) -> Plan | None:
    """Properties set on the rows of a binding or of a group of the map; None for the auto group or without any."""
    kind, name, properties = edit["target"]["kind"], edit["target"]["name"], edit["properties"]
    if kind == "auto" or "color" not in properties:
        return None
    return (surface.Edits if kind == "control" else surface.Groups).color(name, properties["color"])
