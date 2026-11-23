from __future__ import annotations

from littlelib.midi.mapper.mapper import MapperExt
from littlelib.utils.extensions.extensions import requireExtension


def onDeviceChange() -> None:
    """A device was connected to or disconnected from the computer."""
    requireExtension(parent.Mapper, MapperExt).Reconnect()
