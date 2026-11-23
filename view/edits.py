"""The edits of the protocol (`act`, `update`) as plans of `Edits` (bindings), `Groups`, `Pages`, `Pins` and the
presets. Drops: `drops.py`."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.surface.comp.plans import refused
from littlelib.midi.surface.view.presets import recalled

if TYPE_CHECKING:
    from littlelib.midi.surface.comp.edits import Edits
    from littlelib.midi.surface.comp.groups import Groups
    from littlelib.midi.surface.comp.plans import Plan
    from littlelib.midi.surface.core.protocol import Act, Update
    from littlelib.midi.surface.surface import SurfaceExt


# Target kinds whose actions are those of bindings.
BINDINGS = ("control", "selection")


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
