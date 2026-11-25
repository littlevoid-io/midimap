"""The edits of the protocol (`act`, `update`) as plans of `Edits` (bindings), `Groups`, `Pages`, `Pins`, the
presets and the clipboard. Drops: `drops.py`."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.mapper.core.plans import refused
from littlelib.midi.mapper.panel.clipboard import pasted
from littlelib.midi.mapper.panel.presets import recalled

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.editing import Edits
    from littlelib.midi.mapper.core.groups import Groups
    from littlelib.midi.mapper.core.plans import Plan
    from littlelib.midi.mapper.core.protocol import Act, Update
    from littlelib.midi.mapper.mapper import MapperExt


# Target kinds whose actions are those of bindings.
BINDINGS = ("control", "selection")


def acted(mapper: MapperExt, edit: Act, selected: list[str]) -> Plan | None:
    """An action on bindings (of a control, of the selection), a group, the auto group, a page or a preset; None where
    the target has none. Reset and recall: the presets (`presets.py`); paste: the clipboard (`clipboard.py`)."""
    kind, name, action = edit["target"]["kind"], edit["target"]["name"], edit["action"]
    if kind == "preset" or action == "reset":
        return recalled(mapper, edit, selected)
    if action == "paste":
        return pasted(mapper, selected if kind == "selection" else [name])
    if kind in BINDINGS:
        return onBindings(mapper.Edits, edit, selected if kind == "selection" else [name])
    if kind == "auto":
        return onAuto(mapper.Groups, action, edit["control"])
    if kind == "page" and action == "move":
        return mapper.Pages.move(int(name), edit["page"])
    if kind == "page":
        return mapper.Pages.remove(int(name)) if action == "remove" else None
    if action == "move":
        return mapper.Groups.move(name, edit["control"]) if edit["control"] else None
    actions = {"sort": mapper.Groups.sort, "remove": mapper.Groups.remove, "ungroup": mapper.Groups.ungroup}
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


def updated(mapper: MapperExt, edit: Update, selected: list[str]) -> Plan | None:
    """Properties set on the rows of bindings or of a group of the map; None for the auto group, a page or without
    any. A preset rename is a file action (`presets.performed`): a refused name is a plan with its note."""
    kind, name, properties = edit["target"]["kind"], edit["target"]["name"], edit["properties"]
    controls = selected if kind == "selection" else [name]
    if kind == "preset" and "name" in properties:
        note = mapper.Presets.nameNote(properties["name"])
        return refused(mapper.Map, note) if note else None
    if kind in ("auto", "page", "preset"):
        return None
    if "pin" in properties:
        on = properties["pin"]
        return mapper.Pins.group(name, on) if kind == "group" else mapper.Pins.bindings(controls, on)
    if kind == "group" and "group" in properties:
        return mapper.Groups.rename(name, properties["group"])
    if "curve" in properties and kind != "group":
        return mapper.Edits.curve(controls, properties["curve"])
    if "color" not in properties:
        return None
    color = properties["color"]
    return mapper.Groups.color(name, color) if kind == "group" else mapper.Edits.color(controls, color)
