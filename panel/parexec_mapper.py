from __future__ import annotations

from littlelib.midi.mapper.base.extension import requireExtension
from littlelib.midi.mapper.panel.panel import PanelExt


def onValueChange(par: Par, prev) -> None:
    """`Panelkey` or `Panelkeyrequired` of the mapper changed: every socket closes; pages with the key connect again."""
    requireExtension(parent.Panel, PanelExt).Link.closeAll()


def onPulse(par: Par) -> None:
    """`Panelopen`, `Rebuildpanel` or `Panelshowqrcode` of the mapper."""
    panel = requireExtension(parent.Panel, PanelExt)
    if par.name == "Panelshowqrcode":
        panel.Share.show()
    elif par.name == "Rebuildpanel":
        panel.Rebuild()
    else:
        panel.Show()
