from __future__ import annotations

from littlelib.midi.mapper.panel.panel import PanelExt
from littlelib.utils.extensions.extensions import requireExtension


def onTableChange(dat: DAT) -> None:
    """`in_state` or `in_bindings` changed."""
    panel = requireExtension(parent.Panel, PanelExt)
    if dat.name == "in_bindings":
        panel.Publish()
    else:
        panel.Send()
