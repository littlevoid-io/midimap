from __future__ import annotations

from littlelib.midi.mapper.panel.panel import PanelExt
from littlelib.utils.extensions.extensions import requireExtension


def onValueChange(par: Par, prev) -> None:
    """`Page`, `Pages`, `Status`, `Followedoperator`, `Panelmode`, `Paneldriveinedit`, `Panelhardwarepositions`, `Preset`, `Panelkey` or
    `Panelkeyrequired` of the mapper changed. A new key closes every socket: pages with the key connect again."""
    panel = requireExtension(parent.Panel, PanelExt)
    if par.name in ("Panelkey", "Panelkeyrequired"):
        panel.Link.closeAll()
    else:
        panel.Send()


def onPulse(par: Par) -> None:
    """`Panelopen`, `Rebuildpanel` or `Panelshowqrcode` of the mapper."""
    panel = requireExtension(parent.Panel, PanelExt)
    if par.name == "Panelshowqrcode":
        panel.Share.show()
    elif par.name == "Rebuildpanel":
        panel.Rebuild()
    else:
        panel.Show()
