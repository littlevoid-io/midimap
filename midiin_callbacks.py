from __future__ import annotations

from littlelib.midi.mapper.mapper import MapperExt
from littlelib.midi.mapper.panel.panel import PanelExt
from littlelib.utils.extensions.extensions import requireExtension


def onReceiveMIDI(dat: DAT, rowIndex: int, message: str, channel: int, index: int, value: int, input: bool,
                  bytes: bytes) -> None:
    """One device message. A preset action it ran (`preset.save`) sends the state, as the same action of the page."""
    mapper = requireExtension(parent.Mapper, MapperExt)
    mapper.Receive(tuple(bytes))
    if mapper.Presets.unsent():
        requireExtension(parent.Mapper.opex("panel"), PanelExt).Send()
