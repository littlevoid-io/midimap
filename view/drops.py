"""What the screen map asks of the surface: dropped items, and the answer to a preview. Every edit becomes a plan
here; those of `act` and `update`: `edits.py`."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any, NamedTuple

import littlelib.td as td
from littlelib.midi.surface.comp.plans import changed, refused
from littlelib.midi.surface.comp.targets import within
from littlelib.midi.surface.core.rows import ACTION_PARS
from littlelib.midi.surface.view.edits import acted, updated
from littlelib.midi.surface.view.notes import (
    BUTTONS,
    PERFORM,
    PINNED,
    SURFACE,
    fixed,
    noted,
)

if TYPE_CHECKING:
    from littlelib.midi.surface.comp.plans import Plan
    from littlelib.midi.surface.core.protocol import Changes, Edit, Preview
    from littlelib.midi.surface.surface import SurfaceExt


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
    """The plan of an edit the page asks for. A `drop` is one of `items` (None: nothing is dragged); a `refusal`
    changes nothing. The target `selection` is the controls of `selected`. An edit of something pinned changes
    nothing (`fixed`)."""
    note = refusal(surface, items) if edit["type"] == "drop" and items is not None else ""
    if note:
        return refused(surface.Map, note)
    if fixed(surface, edit, items):
        return refused(surface.Map, PINNED)
    if edit["type"] == "act":
        return acted(surface, edit, selected)
    if edit["type"] == "update":
        return updated(surface, edit, selected)
    return None if items is None else land(surface, items, edit["control"], edit["insert"])


def refusal(surface: SurfaceExt, items: Dropped) -> str:
    """Why a drop of `items` binds nothing wherever it lands: the mode `perform`, or pars of the surface none of which
    is an action. Empty when it may bind."""
    comp = surface.ownerComp
    if comp.par.Mode.eval() == "perform":
        return PERFORM
    own = all(within(comp, par.owner) for par in items.pars) and not actionsOf(comp, items.pars)
    return SURFACE if own and not items.sources else ""


def actionsOf(comp: COMP, pars: list[Par]) -> list[str]:
    """The actions of the action pars of the surface (page `Actions`) among `pars`."""
    return [ACTION_PARS[par.name] for par in pars if par.owner == comp and par.name in ACTION_PARS]


def land(surface: SurfaceExt, items: Dropped, control: str, insert: bool) -> Plan | None:
    """Operators are written to the map as groups from `control` on (none: the first control). Action pars of the
    surface bind their actions (`placed`); other pars are bound to the control."""
    if items.sources:
        return surface.Groups.add(items.sources, control)
    if not control:
        return None
    actions = actionsOf(surface.ownerComp, items.pars)
    if actions:
        return placed(surface, actions, control, insert)
    return surface.Edits.assign(control, items.pars, insert)


def placed(surface: SurfaceExt, actions: list[str], control: str, insert: bool) -> Plan | None:
    """Binds `actions` from `control` on; a control other than a button refuses them, with a note."""
    kinds = {item.name: item.kind for item in surface.Map.controls}
    if kinds.get(control) != "button":
        return refused(surface.Map, BUTTONS)
    return surface.Edits.place(control, actions, insert, "Map action")
