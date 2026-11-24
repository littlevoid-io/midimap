"""What the footer of the panel says about an edit: a drop of an operator that has a group, an edit of
something pinned, a drop that binds nothing."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.mapper.comp.targets import ownerPath
from littlelib.midi.mapper.core.pins import pinnedGroups
from littlelib.midi.mapper.core.rows import pinned

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.protocol import Edit
    from littlelib.midi.mapper.mapper import MapperExt
    from littlelib.midi.mapper.panel.drops import Dropped

# The note of an edit of something pinned.
PINNED = "Pinned: unpin to change"
# The note of a drop of an action par on a control other than a button.
BUTTONS = "Actions go on buttons"
# The note of a drop in the mode `perform`.
PERFORM = "Perform: switch to Edit to map"
# The note of a drop of pars of the mapper none of which is an action.
MAPPER_PARS = "Only the Actions pars of the mapper bind"
# The note of a drop of operators that offer no par (`offered`).
NO_PARS = "No custom parameters to map (built-in ones: turn on Built-in Pars)"


def noted(mapper: MapperExt, items: Dropped | None) -> str:
    """The groups of the map that a drop of `items` moves: those of the operators among them; empty for none."""
    root = mapper.Map.root()
    groups = {row.group for row in mapper.Map.rows}
    names = [name for source in (items.sources if items else []) if (name := ownerPath(root, source)) in groups]
    return f"Already on the map, its group moves here: {', '.join(names)}" if names else ""


def fixed(mapper: MapperExt, edit: Edit, items: Dropped | None) -> bool:
    """True for a drop on a pinned control or of an operator whose group is pinned, and for a move onto a pinned
    control or of a pinned binding or group."""
    rows, root = mapper.Map.rows, mapper.Map.root()
    pins, groups = pinned(rows), pinnedGroups(rows)
    if edit["type"] == "drop":
        sources = items.sources if items else []
        return edit["control"] in pins or any(ownerPath(root, source) in groups for source in sources)
    if edit["type"] != "act" or edit["action"] != "move":
        return False
    kind, name = edit["target"]["kind"], edit["target"]["name"]
    held = pins if kind == "control" else groups if kind == "group" else set()
    return edit["control"] in pins or name in held
