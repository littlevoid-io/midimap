"""Targets of map rows: a parameter (`<owner>:<parameter>`) or an action, and the default labels of actions."""
from __future__ import annotations

import re
from typing import NamedTuple

from littlelib.midi.mapper.core.spec import ACTIONS, HOLDS

# A target with `:` is a parameter (`<owner>:<parameter>`); every other target is one of the actions (`ACTIONS`,
# `HOLDS` of `core/spec.py`).
PARAMETER = ":"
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
# The sources of the built-in actions, in the order of the menu of a button.
PAGES, LAYERS, PRESETS = "Pages", "Layers", "Presets"
SECTIONS = (PAGES, LAYERS, PRESETS)


class Listed(NamedTuple):
    """An action a button can take: its target, its label and its source (`Pages`, `Layers`, `Presets`, or the
    label of the source of a flagged pulse, `Owners.actions`)."""

    target: str
    label: str
    source: str


def available(presets: list[str], layers: int, sources: list[Listed]) -> list[Listed]:
    """The actions of the menu of a button: the built-in ones by section (`page.*`; `layer.*`, Shift Layer and a hold
    of each layer up to one past the last; `preset.*` and a recall of each named preset in `presets`), then those of
    the sources."""
    holds = [f"{LAYER}{number}" for number in range(1, layers + 2)]
    built = [*ACTIONS, *HOLDS, *holds, *(f"{PRESET}{name}" for name in presets)]
    listed = [Listed(target, actionLabel(target), _section(target)) for target in built]
    return sorted(listed, key=lambda item: SECTIONS.index(item.source)) + sources


def _section(target: str) -> str:
    return PAGES if target.startswith("page.") else PRESETS if target.startswith(PRESET) else LAYERS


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
