from __future__ import annotations

from midimap.td.base.extension import requireExtension
from midimap.td.panel.panel import PanelExt


def onOffToOn(panelValue: PanelValue) -> None:
    """A click on `link` (the address) or `copy` of `panel_qr`."""
    share = requireExtension(parent.Panel, PanelExt).Share
    if panelValue.owner.name == "copy":
        share.copy()
    else:
        share.open()
