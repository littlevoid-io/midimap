from __future__ import annotations

from littlelib.midi.mapper.mapper import MapperExt
from littlelib.midi.mapper.panel.panel import PanelExt
from littlelib.utils.extensions.extensions import requireExtension


def onOffToOn(channel: Channel, sampleIndex: int, val: float, prev: float) -> None:
    """A tick of `lfo_poll`: 4 per second. A change of `differs` it found sends the state."""
    mapper = requireExtension(parent.Mapper, MapperExt)
    mapper.Poll()
    if mapper.Presets.unsent():
        requireExtension(parent.Mapper.opex("panel"), PanelExt).Send()
