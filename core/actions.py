"""Targets of map rows: a parameter (`<owner>:<parameter>`) or an action, and the default labels of actions."""
from __future__ import annotations

# A target with `:` is a parameter (`<owner>:<parameter>`); every other target is one of the actions.
PARAMETER = ":"
# Action and its default label. Any other `preset.<name>` recalls the preset `name`, labeled with it; `layer.<name>`
# holds the layer `name` while its button is pressed (`docs/layers.md`).
ACTIONS = {"page.next": "Next page", "page.previous": "Previous page", "page.first": "First page",
           "page.last": "Last page", "preset.next": "Next preset",
           "preset.previous": "Previous preset", "preset.new": "New preset", "preset.save": "Save preset",
           "preset.reset": "Reset preset"}
# The pulse par of each action on the page `Actions` of the mapper COMP (`Pagenext`): a pulse runs the action, a
# drop of the par on a button binds it.
ACTION_PARS = {action.replace(".", "").capitalize(): action for action in ACTIONS}
PRESET = "preset."
LAYER = "layer."


def isAction(target: str) -> bool:
    return PARAMETER not in target


def presetName(target: str) -> str:
    """The preset a `preset.<name>` action recalls; empty for any other target (`preset.next` too)."""
    named = isAction(target) and target.startswith(PRESET) and target not in ACTIONS
    return target.removeprefix(PRESET) if named else ""


def layerName(target: str) -> str:
    """The layer a `layer.<name>` action holds; empty for any other target."""
    return target.removeprefix(LAYER) if isAction(target) and target.startswith(LAYER) else ""


def actionLabel(target: str) -> str:
    """The default label of an action: of `ACTIONS`, the name of the preset it recalls, or `Hold <layer>`. Empty:
    no action."""
    layer = layerName(target)
    return ACTIONS.get(target) or presetName(target) or (f"Hold {layer}" if layer else "")
