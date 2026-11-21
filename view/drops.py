"""What the screen map asks of the surface: dropped items and the edits of the protocol, as plans of `Edits`
(bindings) and `Groups`."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any, NamedTuple

import littlelib.td as td

if TYPE_CHECKING:
    from littlelib.midi.surface.comp.edits import Edits
    from littlelib.midi.surface.comp.groups import Groups
    from littlelib.midi.surface.comp.plans import Plan
    from littlelib.midi.surface.core.protocol import Act, Edit, Update
    from littlelib.midi.surface.surface import SurfaceExt


# Target kinds whose actions are those of bindings.
BINDINGS = ("control", "selection")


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


def planned(surface: SurfaceExt, edit: Edit, items: Dropped | None, selected: list[str]) -> Plan | None:
    """The plan of an edit the page asks for. A `drop` is one of `items` (None: nothing is dragged); the target
    `selection` is the controls of `selected`."""
    if edit["type"] == "act":
        return acted(surface, edit, selected)
    if edit["type"] == "update":
        return updated(surface, edit, selected)
    return None if items is None else land(surface, items, edit["control"], edit["insert"])


def land(surface: SurfaceExt, items: Dropped, control: str, insert: bool) -> Plan | None:
    """Operators are written to the map as groups from `control` on (none: the first control), pars are bound to it."""
    if items.sources:
        return surface.Groups.add(items.sources, control)
    return surface.Edits.assign(control, items.pars, insert) if control else None


def acted(surface: SurfaceExt, edit: Act, selected: list[str]) -> Plan | None:
    """An action on bindings (of a control, of the selection), a group of the map or the auto group; None where the
    target has no such action."""
    kind, name, action = edit["target"]["kind"], edit["target"]["name"], edit["action"]
    if kind in BINDINGS:
        return onBindings(surface.Edits, edit, selected if kind == "selection" else [name])
    if kind == "auto":
        return onAuto(surface.Groups, action, edit["control"])
    if action == "move":
        return surface.Groups.move(name, edit["control"]) if edit["control"] else None
    actions = {"sort": surface.Groups.sort, "remove": surface.Groups.remove, "ungroup": surface.Groups.ungroup}
    return actions[action](name) if action in actions else None


def onBindings(edits: Edits, edit: Act, controls: list[str]) -> Plan | None:
    """An action on the bindings of `controls`: one control moves by the rules of a drop, several fill the controls
    from the target on."""
    action, control = edit["action"], edit["control"]
    if action == "move" and control:
        single = edit["target"]["kind"] == "control"
        return edits.move(controls[0], control, edit["insert"]) if single else edits.pack(controls, control)
    actions = {"remove": edits.clear, "group": edits.gather, "ungroup": edits.loosen}
    return actions[action](controls) if action in actions else None


def onAuto(groups: Groups, action: str, control: str) -> Plan | None:
    """An action on the auto group."""
    if action == "move":
        return groups.restart(control) if control else None
    if action == "sort":
        return groups.resort()
    return groups.release(keep=action == "keep") if action in ("remove", "keep") else None


def updated(surface: SurfaceExt, edit: Update, selected: list[str]) -> Plan | None:
    """Properties set on the rows of bindings or of a group of the map; None for the auto group or without any."""
    kind, name, properties = edit["target"]["kind"], edit["target"]["name"], edit["properties"]
    if kind == "group" and "group" in properties:
        return surface.Groups.rename(name, properties["group"])
    if kind == "auto" or "color" not in properties:
        return None
    if kind == "group":
        return surface.Groups.color(name, properties["color"])
    return surface.Edits.color(selected if kind == "selection" else [name], properties["color"])
