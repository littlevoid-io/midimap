"""What the screen map asks of the surface: dropped items and the edits of the protocol, as plans of `Edits`
(bindings) and `Groups`."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any, NamedTuple

import littlelib.td as td
from littlelib.midi.surface.comp.plans import changed, refused
from littlelib.midi.surface.core.rows import ACTION_PARS
from littlelib.midi.surface.view.notes import BUTTONS, PINNED, fixed, noted
from littlelib.midi.surface.view.presets import recalled

if TYPE_CHECKING:
    from littlelib.midi.surface.comp.edits import Edits
    from littlelib.midi.surface.comp.groups import Groups
    from littlelib.midi.surface.comp.plans import Plan
    from littlelib.midi.surface.core.protocol import Act, Changes, Edit, Preview, Update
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


def answered(surface: SurfaceExt, preview: Preview, items: Dropped | None, selected: list[str]) -> Changes:
    """The answer to `preview`: what its edit would change on the page shown, and the note of its plan (`refused`:
    it changes nothing), else a note on a drop of operators that have a group."""
    edit = preview["edit"]
    found = planned(surface, edit, items, selected)
    note = found.note if found and found.note else noted(surface, items) if edit["type"] == "drop" else ""
    refused = bool(found and found.note and not found.changes())
    return {"type": "changes", "id": preview["id"], "changes": changed(found, surface.Map.page()), "note": note,
            "refused": refused}


def planned(surface: SurfaceExt, edit: Edit, items: Dropped | None, selected: list[str]) -> Plan | None:
    """The plan of an edit the page asks for. A `drop` is one of `items` (None: nothing is dragged); the target
    `selection` is the controls of `selected`. An edit of something pinned changes nothing (`fixed`)."""
    if fixed(surface, edit, items):
        return refused(surface.Map, PINNED)
    if edit["type"] == "act":
        return acted(surface, edit, selected)
    if edit["type"] == "update":
        return updated(surface, edit, selected)
    return None if items is None else land(surface, items, edit["control"], edit["insert"])


def land(surface: SurfaceExt, items: Dropped, control: str, insert: bool) -> Plan | None:
    """Operators are written to the map as groups from `control` on (none: the first control). Action pars of the
    surface (page `Actions`) bind their actions (`placed`); other pars are bound to the control."""
    if items.sources:
        return surface.Groups.add(items.sources, control)
    if not control:
        return None
    comp = surface.ownerComp
    actions = [ACTION_PARS[par.name] for par in items.pars if par.owner == comp and par.name in ACTION_PARS]
    return placed(surface, actions, control, insert) if actions else surface.Edits.assign(control, items.pars, insert)


def placed(surface: SurfaceExt, actions: list[str], control: str, insert: bool) -> Plan | None:
    """Binds `actions` from `control` on; a control other than a button refuses them, with a note."""
    kinds = {item.name: item.kind for item in surface.Map.controls}
    if kinds.get(control) != "button":
        return refused(surface.Map, BUTTONS)
    return surface.Edits.place(control, actions, insert, "Map action")


def acted(surface: SurfaceExt, edit: Act, selected: list[str]) -> Plan | None:
    """An action on bindings (of a control, of the selection), a group of the map, the auto group, a page or a preset;
    None where the target has no such action. A reset and a recall are those of the presets (`presets.py`)."""
    kind, name, action = edit["target"]["kind"], edit["target"]["name"], edit["action"]
    if kind == "preset" or action == "reset":
        return recalled(surface, edit, selected)
    if kind in BINDINGS:
        return onBindings(surface.Edits, edit, selected if kind == "selection" else [name])
    if kind == "auto":
        return onAuto(surface.Groups, action, edit["control"])
    if kind == "page":
        pages = {"add": surface.Pages.add, "remove": surface.Pages.remove}
        return pages[action](int(name)) if action in pages else None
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
    actions = {"remove": edits.clear, "group": edits.gather, "ungroup": edits.loosen, "restore": edits.restore}
    return actions[action](controls) if action in actions else None


def onAuto(groups: Groups, action: str, control: str) -> Plan | None:
    """An action on the auto group."""
    if action == "move":
        return groups.restart(control) if control else None
    if action == "sort":
        return groups.resort()
    return groups.release(keep=action == "keep") if action in ("remove", "keep") else None


def updated(surface: SurfaceExt, edit: Update, selected: list[str]) -> Plan | None:
    """Properties set on the rows of bindings or of a group of the map; None for the auto group, a page or without
    any. A preset rename is a file action (`presets.performed`): a refused name is a plan with its note."""
    kind, name, properties = edit["target"]["kind"], edit["target"]["name"], edit["properties"]
    controls = selected if kind == "selection" else [name]
    if kind == "preset" and "name" in properties:
        note = surface.Presets.nameNote(properties["name"])
        return refused(surface.Map, note) if note else None
    if kind in ("auto", "page", "preset"):
        return None
    if "pin" in properties:
        on = properties["pin"]
        return surface.Pins.group(name, on) if kind == "group" else surface.Pins.bindings(controls, on)
    if kind == "group" and "group" in properties:
        return surface.Groups.rename(name, properties["group"])
    if "curve" in properties and kind != "group":
        return surface.Edits.curve(controls, properties["curve"])
    if "color" not in properties:
        return None
    color = properties["color"]
    return surface.Groups.color(name, color) if kind == "group" else surface.Edits.color(controls, color)
