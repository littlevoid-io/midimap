"""What the panel asks of the clipboard of the mapper (`comp/clipboard.py`): a copy of the selected bindings, and a
paste as a plan (also as a preview, for its note)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.mapper.comp.plans import refused
from littlelib.midi.mapper.core.rows import pinned
from littlelib.midi.mapper.panel.notes import PINNED

if TYPE_CHECKING:
    from littlelib.midi.mapper.comp.plans import Plan
    from littlelib.midi.mapper.core.protocol import Act, Update
    from littlelib.midi.mapper.mapper import MapperExt

# The note of a paste in the mode `perform`.
PERFORM = "Perform: switch to Edit to paste"


def copied(mapper: MapperExt, message: Act | Update, selected: list[str]) -> bool:
    """Copies the bindings of a control or of the selected controls (`act` `copy`); not an edit, so never planned.
    True when `message` was one."""
    if message["type"] != "act" or message["action"] != "copy":
        return False
    target = message["target"]
    mapper.Clipboard.copy(selected if target["kind"] == "selection" else [target["name"]])
    return True


def pasted(mapper: MapperExt, selected: list[str]) -> Plan:
    """The plan of a paste (`act` `paste`): from the first selected control in profile order, or, with none, onto the
    controls the bindings were copied from. Refused in `perform` and on a pinned control."""
    if mapper.ownerComp.par.Panelmode.eval() == "perform":
        return refused(mapper.Map, PERFORM)
    start = next((control.name for control in mapper.Map.controls if control.name in selected), "")
    if start in pinned(mapper.Map.rows):
        return refused(mapper.Map, PINNED)
    return mapper.Clipboard.paste(start)
