from __future__ import annotations

from littlelib.midi.surface.view.view import ViewExt
from littlelib.utils.extensions.extensions import requireExtension


def onOffToOn(panelValue: PanelValue) -> None:
    """A click on the panel goes to the page."""
    panel = panelValue.owner.asType(containerCOMP).panel
    requireExtension(parent.View, ViewExt).Click(panel.insideu.val, panel.insidev.val)
