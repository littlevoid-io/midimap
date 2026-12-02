"""What the footer of the panel says about an edit: a drop of an operator that has a group, an edit of
something pinned, a drop that binds nothing."""
from __future__ import annotations

from typing import TYPE_CHECKING

from midimap.core.pins import pinnedGroups
from midimap.core.rows import pinned
from midimap.core.sections import sections

if TYPE_CHECKING:
    from midimap.core.drops import Dropped
    from midimap.core.mapping import Mapping
    from midimap.core.protocol import Edit

# The note of an edit of something pinned.
PINNED = "Pinned: unpin to change"
# The note of a drop of an action par on a control other than a button.
BUTTONS = "Actions can only be assigned to buttons"
# The note of a drop in the mode `perform`.
PERFORM = "Perform: switch to Edit to map"
# The note of a drop of pars of midimap none of which is an action.
MIDIMAP_PARS = "Only the Actions pars of midimap bind"
# The note of a drop of operators that offer no par (`Owners.drivable`).
NO_PARS = "No custom parameters to map (built-in ones: turn on Built-in Pars)"
# The note of a drop of a page (Alt) that offers no par.
NO_PAGE_PARS = "No parameters to map on this page"


def noted(mapping: Mapping, items: Dropped | None) -> str:
    """The groups of the map that a drop of `items` moves: those it maps (`sections`); empty for none."""
    groups = {row.group for row in mapping.rows}
    names = [key for key, _ in (sections(mapping, items) if items else []) if key in groups]
    return f"Already on the map, its group moves here: {', '.join(names)}" if names else ""


def fixed(mapping: Mapping, edit: Edit, items: Dropped | None) -> bool:
    """True for a drop on a pinned control or of an operator or a page whose group is pinned, and for a move onto a
    pinned control or of a pinned binding or group."""
    rows = mapping.rows
    pins, groups = pinned(rows), pinnedGroups(rows)
    if edit["type"] == "drop":
        keys = [key for key, _ in (sections(mapping, items) if items else [])]
        return edit["control"] in pins or any(key in groups for key in keys)
    if edit["type"] != "act" or edit["action"] != "move":
        return False
    kind, name = edit["target"]["kind"], edit["target"]["name"]
    held = pins if kind == "control" else groups if kind == "group" else set()
    return edit["control"] in pins or name in held
