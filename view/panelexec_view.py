from __future__ import annotations

from littlelib.midi.surface.view.view import ViewExt
from littlelib.utils.extensions.extensions import requireExtension

# Where the cursor of the page goes when it left the panel: its top left pixel, which holds nothing. What it hovered
# is released (a point outside the page is not passed on).
REST = (0.0, 1.0)


def onValueChange(panelValue: PanelValue, prev: float) -> None:
    """The cursor of a drag over the panel moved, the wheel turned, or the cursor over the panel or its left button
    changed: the page gets the drag position, the wheel, and of the mouse every move over the panel (the button held
    or not; held, also beyond the panel: `u`, `v`), the press and the release."""
    panel = panelValue.owner.asType(containerCOMP).panel
    view = requireExtension(parent.View, ViewExt)
    held = bool(panel.lselect.val)
    if panelValue.name.startswith("dragroll"):
        view.Drags.point(panel.dragrollu.val, panel.dragrollv.val)
    elif panelValue.name == "wheel":
        if panelValue.val:
            view.Panel.wheel(int(panelValue.val))
    elif held or panel.inside.val:
        inside, cursor = (panel.insideu.val, panel.insidev.val), (panel.u.val, panel.v.val)
        view.Panel.mouse(inside, cursor, held, bool(panel.ctrl.val), bool(panel.shift.val))
    else:
        view.Panel.mouse(REST, REST, False)
