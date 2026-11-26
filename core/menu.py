"""An action a button takes from its menu on the panel (`update` with `action`, `docs/mapping.md#actions`): one row on
every page of the layer shown, or of the Shift layer, in place of the rows of that control there; and the Shift
action of each control (`state.shifts`)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.mapper.core.actions import SHIFTED, actionLabel, isAction
from littlelib.midi.mapper.core.notes import BUTTONS, PINNED
from littlelib.midi.mapper.core.plans import refused, whole
from littlelib.midi.mapper.core.rows import Row

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.host import Host
    from littlelib.midi.mapper.core.plans import Plan


def known(host: Host, target: str) -> bool:
    """True for a built-in action (`actionLabel`) or a flagged action of a source (`Owners.actions`)."""
    if isAction(target):
        return bool(actionLabel(target))
    return target in {item.target for item in host.map.owners.actions()}


def assigned(host: Host, control: str, target: str, shift: bool) -> Plan | None:
    """`control` takes the action `target` on every page of the layer shown (`shift`: of the Shift layer), in place of
    its rows there; an empty `target` with `shift` removes its Shift rows (else `remove` clears). A control other than
    a button and a pinned one refuse it, with a note; an unknown action does nothing."""
    mapping = host.map
    kinds = {item.name: item.kind for item in mapping.controls}
    if kinds.get(control) != "button":
        return refused(mapping, BUTTONS)
    if any(row.pin and row.control == control for row in mapping.rows):
        return refused(mapping, PINNED)
    if (target and not known(host, target)) or (not target and not shift):
        return None
    layer = SHIFTED if shift else mapping.layer()
    before = mapping.state()
    rows = [row for row in mapping.all if row.control != control or row.layer != layer]
    if not shift:
        mapping.auto.clear(control, None)
    added = [Row(control, target, layer=layer)] if target else []
    return whole(mapping, "Map action" if target else "Clear Shift action", before, rows + added)


def shifts(rows: list[Row]) -> dict[str, str]:
    """The Shift action of each control, for its menu: the target of its row on every page of the Shift layer (the
    row `assigned` with `shift` adds). Controls without one are left out."""
    return {row.control: row.target for row in reversed(rows) if row.layer == SHIFTED and row.page is None}
