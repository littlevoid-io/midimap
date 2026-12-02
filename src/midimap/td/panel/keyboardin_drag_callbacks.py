from __future__ import annotations

from typing import Any

from midimap.td.base.extension import requireExtension
from midimap.td.panel.panel import PanelExt


def onKey(dat: keyboardinDAT, keyInfo: Any) -> None:
    """A key went down or up anywhere in TouchDesigner: a drag over the panel follows Alt and Shift (`Drags.switch`:
    1 for Alt, 2 with Shift too). The panel values `alt`, `ctrl` and `shift` are not set during a drag from outside
    the panel (TouchDesigner 2025.33230); a key of any name corrects a release that was missed while another program
    had the focus."""
    held = (1 + bool(keyInfo.shift)) if keyInfo.alt else 0
    requireExtension(parent.Panel, PanelExt).Drags.switch(held)
