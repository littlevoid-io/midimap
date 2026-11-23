from __future__ import annotations

from littlelib.midi.surface.view.view import ViewExt
from littlelib.utils.extensions.extensions import requireExtension


def onOffToOn(panelValue: PanelValue) -> None:
    """A click on `link` (the address) or `copy` of `panel_qr`."""
    share = requireExtension(parent.View, ViewExt).Share
    if panelValue.owner.name == "copy":
        share.copy()
    else:
        share.open()
