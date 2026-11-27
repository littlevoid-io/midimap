from __future__ import annotations

from midimap.base.extension import requireExtension
from midimap.midimap import MidimapExt


def onDeviceChange() -> None:
    """A device was connected to or disconnected from the computer."""
    requireExtension(parent.Midimap, MidimapExt).Reconnect()
