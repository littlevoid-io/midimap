"""State of every control as a table (`table_state` in TouchDesigner) and as the snapshot the screen map draws."""
from __future__ import annotations

from typing import Any

from littlelib.midi.surface.core.profile import Control
from littlelib.midi.surface.core.session import State

STATE_COLUMNS: tuple[str, ...] = ("control", "kind", "row", "column", "target", "label", "text", "position", "color", "group",
                                   "auto")
NUMBERS = ("row", "column")


def stateCells(controls: list[Control], states: list[State]) -> list[list[str]]:
    """The state table: one row per control of the profile, in profile order. Empty cell: no position, no color."""
    byControl = {state.control: state for state in states}
    return [list(STATE_COLUMNS)] + [_cells(control, byControl.get(control.name)) for control in controls]


def snapshot(cells: list[list[str]], **info: Any) -> dict[str, Any]:
    """The message for the screen map: the controls of a state table, and `info` (page, pages, selected,
    status)."""
    header, *rows = cells or [[]]
    return {"type": "state", "controls": [_control(dict(zip(header, row, strict=False))) for row in rows], **info}


def _cells(control: Control, state: State | None) -> list[str]:
    layout = [control.name, control.kind, str(control.row), str(control.column)]
    if state is None:
        return [*layout, "", "", "", "", "", "", ""]
    position = "" if state.position is None else f"{state.position:.4f}"
    return [*layout, state.target, state.label, state.text, position, state.color or "", state.group, "1" if state.auto else ""]


def _control(cells: dict[str, str]) -> dict[str, Any]:
    control: dict[str, Any] = {name: int(cells[name]) if name in NUMBERS else cells[name] for name in STATE_COLUMNS}
    control["position"] = float(cells["position"]) if cells["position"] else None
    control["color"] = cells["color"] or None
    control["auto"] = cells["auto"] == "1"
    return control
