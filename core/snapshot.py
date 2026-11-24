"""What the map UI draws, as tables (`table_state` and `table_bindings` in TouchDesigner) and as its messages: the
state of every control on the page shown, and the bindings of every page."""
from __future__ import annotations

from collections.abc import Collection, Mapping

from littlelib.midi.mapper.core.events import State
from littlelib.midi.mapper.core.lights import Light
from littlelib.midi.mapper.core.params import Binding, tint
from littlelib.midi.mapper.core.profile import Control
from littlelib.midi.mapper.core.protocol import (
    Bindings,
    Bound,
    ControlState,
    Mode,
    Snapshot,
    Target,
)

STATE_COLUMNS: tuple[str, ...] = ("control", "kind", "row", "column", "width", "height", "join", "legend", "icon",
                                   "size", "target", "label", "text", "position", "color", "group", "auto", "pinned", "curve", "layer", "type",
                                   "steps", "index", "origin", "physical", "pickup", "changed", "warning")
BINDING_COLUMNS: tuple[str, ...] = ("page", "control", "target", "label", "color", "group", "auto")
NUMBERS = ("row", "column")


def stateCells(profile: list[Control], states: list[State], changed: Collection[str] = (),
               warnings: Mapping[str, str] | None = None) -> list[list[str]]:
    """The state table: one row per row of the profile (fixed kinds too), in profile order. Empty cell: no position,
    color, curve, step, origin or physical position. Preset marks: the `changed` controls, the recall `warnings` by
    control."""
    byControl = {state.control: state for state in states}
    marks = [(control.name in changed, (warnings or {}).get(control.name, "")) for control in profile]
    return [list(STATE_COLUMNS)] + [[*_cells(control, byControl.get(control.name)), "1" if mark else "", warning]
                                    for control, (mark, warning) in zip(profile, marks, strict=True)]


def snapshot(cells: list[list[str]], page: int, pages: int, selected: list[str], status: str, device: str, mode: Mode,
             positions: bool, editDrive: bool = False, draft: bool = False, presets: list[str] | None = None,
             preset: str = "", differs: bool = False, note: str = "", layer: int = 1, held: int = 0,
             layers: int = 1) -> Snapshot:
    """The `state` message: the controls of a state table, the page shown, the selected controls, the status of the
    device, its name, the mode, whether bound encoders and faders show their device positions, whether hit areas
    drive in `edit`, whether the page shown is the draft, the named presets, the current preset (empty: the live
    state), whether the mapper differs from it, the preset note, the layer picked (`Layer`), the layer held at the device
    (0: none) and the number of layers."""
    header, *rows = cells or [[]]
    controls = [_control(dict(zip(header, row, strict=False))) for row in rows]
    return {"type": "state", "controls": controls, "page": page, "pages": pages, "selected": selected, "status": status,
            "device": device, "mode": mode, "editDrive": editDrive, "positions": positions, "draft": draft,
            "presets": presets or [], "preset": preset, "differs": differs, "note": note, "layer": layer, "held": held,
            "layers": layers}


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


def bound(cells: list[list[str]], unsorted: list[Target], restorable: list[str],
          unpinnable: list[Target]) -> Bindings:
    """The `bindings` message: the rows of a bindings table, the groups a sort would change, the controls a restore
    would change and the groups a pin would refuse."""
    header, *rows = cells or [[]]
    return {"type": "bindings", "bindings": [_bound(dict(zip(header, row, strict=False))) for row in rows],
            "unsorted": unsorted, "restorable": restorable, "unpinnable": unpinnable}


def _cells(control: Control, state: State | None) -> list[str]:
    layout = [control.name, control.kind, str(control.row), str(control.column), str(control.width),
              str(control.height), control.join, control.legend, control.icon, str(control.size)]
    if state is None:
        return [*layout, *[""] * 16]
    flags = ["1" if flag else "" for flag in (state.auto, state.pinned)]
    binding = [state.target, state.label, state.text, _number(state.position), state.color or "", state.group, *flags,
               state.curve, str(state.layer) if state.layer > 1 else ""]
    return [*layout, *binding, *_light(state.light), _number(state.physical), "1" if state.pickup else ""]


def _light(light: Light | None) -> list[str]:
    if light is None:
        return ["", "", "", ""]
    index = "" if light.index is None else str(light.index)
    return [light.form, str(light.steps) if light.steps else "", index, _number(light.origin)]


def _number(value: float | None) -> str:
    return "" if value is None else f"{value:.4f}"


def _optional(cell: str) -> float | None:
    return float(cell) if cell else None


def _control(cells: dict[str, str]) -> ControlState:
    return ControlState(control=cells["control"], kind=cells["kind"], row=int(cells["row"]), column=int(cells["column"]),
                        width=int(cells["width"]), height=int(cells["height"]), join=cells["join"],
                        legend=cells["legend"], icon=cells["icon"], size=int(cells["size"]), target=cells["target"], label=cells["label"],
                        text=cells["text"], position=_optional(cells["position"]), color=cells["color"] or None,
                        group=cells["group"], auto=cells["auto"] == "1", pinned=cells["pinned"] == "1",
                        curve=cells["curve"], layer=int(cells["layer"] or 1), type=cells["type"], steps=int(cells["steps"] or 0),
                        index=int(cells["index"]) if cells["index"] else None, origin=_optional(cells["origin"]),
                        physical=_optional(cells["physical"]), pickup=cells["pickup"] == "1",
                        changed=cells["changed"] == "1", warning=cells["warning"])


def _bound(cells: dict[str, str]) -> Bound:
    return Bound(page=int(cells["page"]), control=cells["control"], target=cells["target"], label=cells["label"],
                 color=cells["color"], group=cells["group"], auto=cells["auto"] == "1")
