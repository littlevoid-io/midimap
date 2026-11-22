from __future__ import annotations

from littlelib.midi.surface.surface import SurfaceExt
from littlelib.utils.extensions.extensions import requireExtension


def onDeviceChange() -> None:
    """A device was connected to or disconnected from the computer."""
    requireExtension(parent.Surface, SurfaceExt).Reconnect()
