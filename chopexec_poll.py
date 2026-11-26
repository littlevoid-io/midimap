from __future__ import annotations

from littlelib.midi.mapper.mapper import MapperExt
from littlelib.utils.extensions.extensions import requireExtension


def onOffToOn(channel: Channel, sampleIndex: int, val: float, prev: float) -> None:
    """A tick of `lfo_poll`: 4 per second (`Host.poll`)."""
    requireExtension(parent.Mapper, MapperExt).Poll()
