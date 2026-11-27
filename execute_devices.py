from __future__ import annotations

from littlelib.midi.mapper.base.extension import requireExtension
from littlelib.midi.mapper.mapper import MapperExt


def onDeviceChange() -> None:
    """A device was connected to or disconnected from the computer."""
    requireExtension(parent.Mapper, MapperExt).Reconnect()
