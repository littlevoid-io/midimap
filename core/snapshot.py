"""What the map UI draws, as tables (`table_state` and `table_bindings` in TouchDesigner) and as its messages: the
state of every control on the page shown, and the bindings of every page."""
from __future__ import annotations

from littlelib.midi.surface.core.events import State
from littlelib.midi.surface.core.params import Binding, tint
from littlelib.midi.surface.core.profile import Control
from littlelib.midi.surface.core.protocol import Bindings, Bound, ControlState, Snapshot

STATE_COLUMNS: tuple[str, ...] = ("control", "kind", "row", "column", "target", "label", "text", "position", "color", "group",
                                   "auto", "pinned")
BINDING_COLUMNS: tuple[str, ...] = ("page", "control", "target", "label", "color", "group", "auto")
NUMBERS = ("row", "column")


def stateCells(controls: list[Control], states: list[State]) -> list[list[str]]:
    """The state table: one row per control of the profile, in profile order. Empty cell: no position, no color."""
    byControl = {state.control: state for state in states}
    return [list(STATE_COLUMNS)] + [_cells(control, byControl.get(control.name)) for control in controls]


def snapshot(cells: list[list[str]], page: int, pages: int, selected: list[str], status: str) -> Snapshot:
    """The `state` message: the controls of a state table, the page shown, the selected controls and the status."""
    header, *rows = cells or [[]]
    controls = [_control(dict(zip(header, row, strict=False))) for row in rows]
    return {"type": "state", "controls": controls, "page": page, "pages": pages, "selected": selected, "status": status}


def bindingCells(pages: list[list[Binding]]) -> list[list[str]]:
    """The bindings table: the first binding of each control, page by page (`pages[0]`: page 1)."""
    rows = [list(BINDING_COLUMNS)]
    for number, bindings in enumerate(pages, start=1):
        first: dict[str, Binding] = {}
        for binding in bindings:
            first.setdefault(binding.control, binding)
        rows += [[str(number), control, binding.target, binding.label, tint(binding.color, binding.auto),
                  binding.group, "1" if binding.auto else ""] for control, binding in first.items()]
    return rows


def bound(cells: list[list[str]]) -> Bindings:
    """The `bindings` message: the rows of a bindings table."""
    header, *rows = cells or [[]]
    return {"type": "bindings", "bindings": [_bound(dict(zip(header, row, strict=False))) for row in rows]}


def _cells(control: Control, state: State | None) -> list[str]:
    layout = [control.name, control.kind, str(control.row), str(control.column)]
    if state is None:
        return [*layout, "", "", "", "", "", "", "", ""]
    position = "" if state.position is None else f"{state.position:.4f}"
    flags = ["1" if flag else "" for flag in (state.auto, state.pinned)]
    return [*layout, state.target, state.label, state.text, position, state.color or "", state.group, *flags]


def _control(cells: dict[str, str]) -> ControlState:
    return ControlState(control=cells["control"], kind=cells["kind"], row=int(cells["row"]), column=int(cells["column"]),
                        target=cells["target"], label=cells["label"], text=cells["text"],
                        position=float(cells["position"]) if cells["position"] else None, color=cells["color"] or None,
                        group=cells["group"], auto=cells["auto"] == "1", pinned=cells["pinned"] == "1")


def _bound(cells: dict[str, str]) -> Bound:
    return Bound(page=int(cells["page"]), control=cells["control"], target=cells["target"], label=cells["label"],
                 color=cells["color"], group=cells["group"], auto=cells["auto"] == "1")
