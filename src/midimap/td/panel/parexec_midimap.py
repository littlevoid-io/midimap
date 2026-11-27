from __future__ import annotations

from midimap.td.base.extension import requireExtension
from midimap.td.panel.panel import PanelExt


def onValueChange(par: Par, prev) -> None:
    """`Panelkey` or `Panelkeyrequired` of the `midimap` COMP changed: every socket closes; pages with the key connect
    again."""
    requireExtension(parent.Panel, PanelExt).Link.closeAll()


def onPulse(par: Par) -> None:
    """`Panelopen`, `Rebuildpanel` or `Panelshowqrcode` of the `midimap` COMP."""
    panel = requireExtension(parent.Panel, PanelExt)
    if par.name == "Panelshowqrcode":
        panel.Share.show()
    elif par.name == "Rebuildpanel":
        panel.Rebuild()
    else:
        panel.Show()
