"""Auto-map: lays parameters onto the free controls of a profile, page by page."""
from __future__ import annotations

from littlelib.midi.surface.surface_params import SWITCHES, Param
from littlelib.midi.surface.surface_profile import Control
from littlelib.midi.surface.surface_rows import Row

# Control kinds a parameter takes, in order of preference.
CONTINUOUS = ("encoder", "fader")
SWITCH = ("button",)


def autoRows(params: list[Param], controls: list[Control], manual: list[Row]) -> list[Row]:
    """Rows for the parameters no manual row targets, in parameter order: switches on buttons, everything else on
    encoders, then faders. Only controls with feedback are used. A control with a manual row is skipped on the pages
    of that row. Parameters that find no control on a page go to the next page."""
    taken = {row.target for row in manual}
    free = [param for param in params if param.target not in taken]
    switches = [param for param in free if param.style in SWITCHES]
    others = [param for param in free if param.style not in SWITCHES]
    return _layout(others, _slots(controls, CONTINUOUS), manual) + _layout(switches, _slots(controls, SWITCH), manual)


def _slots(controls: list[Control], kinds: tuple[str, ...]) -> list[str]:
    """Controls of `kinds` with feedback: by kind, then in profile order."""
    return [control.name for kind in kinds for control in controls if control.kind == kind and control.index is not None]


def _layout(params: list[Param], slots: list[str], manual: list[Row]) -> list[Row]:
    rows: list[Row] = []
    page = 1
    while len(rows) < len(params):
        blocked = {row.control for row in manual if row.page in (None, page)}
        available = [slot for slot in slots if slot not in blocked]
        if not available and not _laterPages(manual, page):
            break
        batch = params[len(rows):len(rows) + len(available)]
        rows += [Row(slot, param.target, page) for slot, param in zip(available, batch)]
        page += 1
    return rows


def _laterPages(manual: list[Row], page: int) -> bool:
    """True when a manual row names a page after `page`: the blocked controls may differ there."""
    return any(row.page is not None and row.page > page for row in manual)
