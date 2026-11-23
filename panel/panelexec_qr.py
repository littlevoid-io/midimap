from __future__ import annotations

from littlelib.midi.mapper.panel.panel import PanelExt
from littlelib.utils.extensions.extensions import requireExtension


def onOffToOn(panelValue: PanelValue) -> None:
    """A click on `link` (the address) or `copy` of `panel_qr`."""
    share = requireExtension(parent.Panel, PanelExt).Share
    if panelValue.owner.name == "copy":
        share.copy()
    else:
        share.open()
