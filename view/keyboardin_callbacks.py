from __future__ import annotations

from typing import Any

from littlelib.midi.surface.view.view import ViewExt
from littlelib.utils.extensions.extensions import requireExtension


def onKey(dat: keyboardinDAT, keyInfo: Any) -> None:
    """A key went down while the panel has the focus: the page gets it (text for a field of it)."""
    if keyInfo.state:
        view = requireExtension(parent.View, ViewExt)
        view.Key(keyInfo.key, keyInfo.character, bool(keyInfo.ctrl), bool(keyInfo.shift))
