"""What the panel asks of the host: dropped items, and the answer to a preview. Every edit becomes a plan here; those of
`act` and `update`: `requests.py`. The host turns what is dropped into handles of its ports (`Dropped`)."""
from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from midimap.core.actions import ACTION_PARS
from midimap.core.notes import (
    BUTTONS,
    MIDIMAP_PARS,
    NO_PAGE_PARS,
    NO_PARS,
    PERFORM,
    PINNED,
    fixed,
    noted,
)
from midimap.core.plans import changed, refused
from midimap.core.requests import acted, updated
from midimap.core.sections import sections

if TYPE_CHECKING:
    from midimap.core.host import Host
    from midimap.core.plans import Plan
    from midimap.core.ports import Owners
    from midimap.core.protocol import Changes, Edit, Preview


class Dropped(NamedTuple):
    """Items dragged over or dropped on the panel: pars (`Targets` handles) and operators (`Owners` handles).
    `alternate`: 1 while Alt is held, 2 with Shift too, else 0. Held, operators map in another mode and pars map
    the page they sit on (`sections`)."""

    pars: list[object]
    sources: list[object]
    alternate: int = 0


def answered(host: Host, preview: Preview, items: Dropped | None, selected: list[str]) -> Changes:
    """The answer to `preview`: what its edit would change on the page shown, and the note of its plan (`refused`:
    it changes nothing), else a note on a drop of operators that have a group."""
    edit, mapping = preview["edit"], host.map
    found = planned(host, edit, items, selected)
    note = found.note if found and found.note else noted(mapping, items) if edit["type"] == "drop" else ""
    refused = bool(found and found.note and not found.changes())
    return {"type": "changes", "id": preview["id"], "changes": changed(found, mapping.page(), mapping.layer()),
            "note": note, "refused": refused}


def planned(host: Host, edit: Edit, items: Dropped | None, selected: list[str]) -> Plan | None:
    """The plan of an edit the page asks for. A `drop` is one of `items` (None: nothing is dragged); a `refusal`
    changes nothing. The target `selection` is the controls of `selected`. An edit of something pinned changes
    nothing (`fixed`)."""
    note = refusal(host, items) if edit["type"] == "drop" and items is not None else ""
    if note:
        return refused(host.map, note)
    if fixed(host.map, edit, items):
        return refused(host.map, PINNED)
    if edit["type"] == "act":
        return acted(host, edit, selected)
    if edit["type"] == "update":
        return updated(host, edit, selected)
    return None if items is None else land(host, items, edit["control"], edit["insert"])


def refusal(host: Host, items: Dropped) -> str:
    """Why a drop of `items` binds nothing wherever it lands: the mode `perform`, pars of midimap none of which
    is an action, operators that offer no par, or pages (`sections`) that offer none. Empty when it may bind."""
    owners = host.map.owners
    if host.map.store.mode == "perform":
        return PERFORM
    actions = actionsOf(owners, items.pars)
    if items.sources and not items.pars and not any(owners.drivable(source) for source in items.sources):
        return NO_PARS
    if all(owners.inside(par) for par in items.pars) and not actions and not items.sources:
        return MIDIMAP_PARS
    paged = bool(items.sources) or (items.alternate and not actions)
    return NO_PAGE_PARS if paged and not sections(host.map, items) else ""


def actionsOf(owners: Owners, pars: list[object]) -> list[str]:
    """The actions of the action pars of midimap (page `Actions`) among `pars`."""
    return [ACTION_PARS[name] for par in pars if (name := owners.own(par)) is not None and name in ACTION_PARS]


def land(host: Host, items: Dropped, control: str, insert: bool) -> Plan | None:
    """Operators, and with `alternate` the pages of pars, are written to the map as groups from `control` on (none:
    the first control; `sections`). Action pars of midimap bind their actions (`placed`); other pars are bound to the
    control, which is a button if one of them is an action of its source (`Param.action`)."""
    actions = actionsOf(host.map.owners, items.pars)
    if items.sources or (items.alternate and not actions):
        return host.groups.add(sections(host.map, items), control)
    if not control:
        return None
    if actions:
        return placed(host, actions, control, insert)
    if _flagged(host, items.pars) and _kind(host, control) != "button":
        return refused(host.map, BUTTONS)
    return host.edits.assign(control, items.pars, insert)


def _flagged(host: Host, pars: list[object]) -> bool:
    targets = host.map.targets
    return any((param := targets.describe("", par)) is not None and param.action for par in pars)


def _kind(host: Host, control: str) -> str:
    return next((item.kind for item in host.map.controls if item.name == control), "")


def placed(host: Host, actions: list[str], control: str, insert: bool) -> Plan | None:
    """Binds `actions` from `control` on; a control other than a button refuses them, with a note."""
    if _kind(host, control) != "button":
        return refused(host.map, BUTTONS)
    return host.edits.place(control, actions, insert, "Map action")
