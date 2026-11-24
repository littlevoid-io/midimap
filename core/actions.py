"""Targets of map rows: a parameter (`<owner>:<parameter>`) or an action, and the default labels of actions."""
from __future__ import annotations

import re

# A target with `:` is a parameter (`<owner>:<parameter>`); every other target is one of the actions.
PARAMETER = ":"
# Action and its default label. Any other `preset.<name>` recalls the preset `name`, labeled with it. The holds
# (`HOLDS`, `layer.<n>`) are actions too (`docs/layers.md`).
ACTIONS = {"page.next": "Next page", "page.previous": "Previous page", "page.first": "First page",
           "page.last": "Last page", "layer.previous": "Previous layer", "layer.next": "Next layer",
           "preset.next": "Next preset",
           "preset.previous": "Previous preset", "preset.new": "New preset", "preset.save": "Save preset",
           "preset.reset": "Reset preset"}
# The pulse par of each action on the page `Actions` of the mapper COMP (`Pagenext`): a pulse runs the action, a
# drop of the par on a button binds it.
ACTION_PARS = {action.replace(".", "").capitalize(): action for action in ACTIONS}
PRESET = "preset."
LAYER = "layer."
# A layer number: from 1, without a leading zero.
NUMBER = re.compile(r"[1-9][0-9]*$")
# The layer of a Shift binding, `shift` in the map and the profile: live while Shift Layer is held. As a hold: one
# above the current layer.
SHIFTED = 0
SHIFT = "shift"
# The layer step of an action: it moves the current layer (`Layer`).
STEPS = {"layer.previous": -1, "layer.next": 1}
# Holds without a number: while pressed, Shift Layer shows the layer above the current one. `layer.<n>` holds layer
# `n` (from 1).
HOLDS = {f"{LAYER}{SHIFT}": "Shift Layer"}


def isAction(target: str) -> bool:
    return PARAMETER not in target


def presetName(target: str) -> str:
    """The preset a `preset.<name>` action recalls; empty for any other target (`preset.next` too)."""
    named = isAction(target) and target.startswith(PRESET) and target not in ACTIONS
    return target.removeprefix(PRESET) if named else ""


def layerCell(cell: str) -> int:
    """The layer a layer cell or a profile default names: a number from 1 or `shift` (`SHIFTED`); -1 for any other."""
    return int(cell) if NUMBER.match(cell) else SHIFTED if cell == SHIFT else -1


def heldLayer(target: str) -> int | None:
    """The layer a hold holds: `n` of `layer.<n>`, `SHIFTED` of Shift Layer; None for any other target."""
    number = target.removeprefix(LAYER)
    if target in HOLDS:
        return SHIFTED
    return int(number) if target.startswith(LAYER) and NUMBER.match(number) else None


def actionLabel(target: str) -> str:
    """The default label of an action: of `ACTIONS` or `HOLDS`, the name of the preset it recalls, or
    `Hold layer <n>`. Empty: no action."""
    layer = heldLayer(target)
    named = ACTIONS.get(target) or HOLDS.get(target) or presetName(target)
    return named or (f"Hold layer {layer}" if layer else "")
