from __future__ import annotations

from midimap.td.base.extension import requireExtension
from midimap.td.midimap import MidimapExt


def onDeviceChange() -> None:
    """A device was connected to or disconnected from the computer."""
    requireExtension(parent.Midimap, MidimapExt).Reconnect()
