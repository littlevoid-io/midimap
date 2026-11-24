from __future__ import annotations

from typing import Any

from littlelib.midi.mapper.panel.panel import PanelExt
from littlelib.utils.extensions.extensions import requireExtension


def onKey(dat: keyboardinDAT, keyInfo: Any) -> None:
    """A key went down while the panel has the focus: the page gets it (text for a field of it). Cmd of macOS counts as
    Ctrl."""
    if keyInfo.state:
        panel = requireExtension(parent.Panel, PanelExt)
        panel.Key(keyInfo.key, keyInfo.character, bool(keyInfo.ctrl or keyInfo.cmd), bool(keyInfo.shift))
