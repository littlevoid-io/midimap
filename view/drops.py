"""What the screen map asks of the surface: dropped items and the actions of a group tab, as edits of the map."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any, NamedTuple

import littlelib.td as td

if TYPE_CHECKING:
    from littlelib.midi.surface.comp.edits import Edits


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


def land(edits: Edits, items: Dropped, control: str, insert: bool) -> None:
    """Operators are written to the map as groups from `control` on (none: the first control), pars are bound to it."""
    if items.sources:
        edits.group(items.sources, control)
    elif control:
        edits.assign(control, items.pars, insert)


def regroup(edits: Edits, name: str, auto: bool, action: str, control: str) -> None:
    """An action of a group tab: `move` (to `control`), `remove`, and for the auto group `keep` (write it to the
    map)."""
    if auto and action == "move":
        edits.restart(control)
    elif auto and action in ("keep", "remove"):
        edits.release(keep=action == "keep")
    elif action == "move":
        edits.regroup(name, control)
    elif action == "remove":
        edits.remove(name)
