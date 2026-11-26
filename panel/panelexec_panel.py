from __future__ import annotations

from littlelib.midi.mapper.panel.panel import PanelExt
from littlelib.utils.extensions.extensions import requireExtension

# Where the cursor of the page goes when it left the panel: its top left pixel, which holds nothing. What it hovered
# is released (a point outside the page is not passed on).
REST = (0.0, 1.0)
# The size of the panel's window.
SIZE = ("screenw", "screenh")


def onValueChange(panelValue: PanelValue, prev: float) -> None:
    """The panel was resized: the page gets its new size (`view.py`). Else the mouse (`_mouse`); when the pointer
    enters or leaves, the place of the window is stored (it may have moved)."""
    panel = requireExtension(parent.Panel, PanelExt)
    if panelValue.name in SIZE:
        panel.View.changed()
        return
    if panelValue.name == "inside":
        panel.View.store()
    _mouse(panel, panelValue)


def _mouse(panel: PanelExt, panelValue: PanelValue) -> None:
    """The cursor of a drag over the panel moved, the wheel turned, the right button was pressed, or the cursor over
    the panel or its left button changed: the page gets the drag position, the wheel, a right click (the menu of a
    control), and of the mouse every move over the panel (the button held or not; held, also beyond the panel: `u`,
    `v`), the press and the release. The link shows the page's cursor while the pointer is inside."""
    values = panelValue.owner.asType(containerCOMP).panel
    panel.Link.inside(bool(values.inside.val))
    held = bool(values.lselect.val)
    if panelValue.name.startswith("dragroll"):
        panel.Drags.point(values.dragrollu.val, values.dragrollv.val)
    elif panelValue.name == "wheel":
        if panelValue.val:
            panel.Mouse.wheel(int(panelValue.val))
    elif panelValue.name == "rselect":
        if panelValue.val and values.inside.val:
            panel.Mouse.menu((values.insideu.val, values.insidev.val))
    elif held or values.inside.val:
        inside, cursor = (values.insideu.val, values.insidev.val), (values.u.val, values.v.val)
        panel.Mouse.mouse(inside, cursor, held, bool(values.ctrl.val), bool(values.shift.val))
    else:
        panel.Mouse.mouse(REST, REST, False)
