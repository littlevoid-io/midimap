"""What the screen map asks of the surface: dropped items and the actions of a group tab, as edits of the map."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any, NamedTuple

import littlelib.td as td

if TYPE_CHECKING:
    from littlelib.midi.surface.surface_edits import Edits


class Dropped(NamedTuple):
    """Items dragged over or dropped on the panel."""

    pars: list[Par]
    sources: list[OP]
    # Shift was held: the operators are auto-mapped, not written to the map.
    auto: bool = False


def droppedPars(item: Any) -> list[Par]:
    """The pars of a dropped item: a parameter arrives as a ParGroup. Anything else: none."""
    if isinstance(item, td.ParGroup):
        return list(item)
    return [item] if isinstance(item, td.Par) else []


def dropped(items: list[Any], auto: bool = False) -> Dropped | None:
    """The pars and operators among `items`; None without any."""
    pars = [par for item in items for par in droppedPars(item)]
    sources = [item for item in items if isinstance(item, td.OP)]
    return Dropped(pars, sources, auto) if pars or sources else None


def land(edits: Edits, items: Dropped, control: str, insert: bool) -> None:
    """Operators are mapped from `control` on (none: the first control), pars are bound to it."""
    if items.sources:
        edits.automap(items.sources, control, keep=not items.auto)
    elif control:
        edits.assign(control, items.pars, insert)


def regroup(edits: Edits, key: str, action: str, control: str) -> None:
    """An action of a group tab: `move` (to `control`), `keep` (write to the map), `remove`."""
    if action == "move":
        edits.regroup(key, control)
    elif action in ("keep", "remove"):
        edits.release([key], keep=action == "keep")
