from __future__ import annotations

from littlelib.midi.surface.view.view import ViewExt
from littlelib.utils.extensions.extensions import requireExtension


def onValueChange(panelValue: PanelValue, prev: float) -> None:
    """The cursor of a drag over the panel moved, or the left button or the cursor over it changed: the page gets the
    drag position, and of the mouse the press, the moves while the button is held, and the release."""
    panel = panelValue.owner.asType(containerCOMP).panel
    view = requireExtension(parent.View, ViewExt)
    held = bool(panel.lselect.val)
    if panelValue.name.startswith("dragroll"):
        view.Point(panel.dragrollu.val, panel.dragrollv.val)
    elif held or panelValue.name == "lselect":
        view.Mouse(panel.insideu.val, panel.insidev.val, held)
