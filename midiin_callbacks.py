from __future__ import annotations

from littlelib.midi.mapper.mapper import MapperExt
from littlelib.utils.extensions.extensions import requireExtension


def onReceiveMIDI(dat: DAT, rowIndex: int, message: str, channel: int, index: int, value: int, input: bool,
                  bytes: bytes) -> None:
    """One device message; a preset action it ran sends the state (`Host.input`)."""
    requireExtension(parent.Mapper, MapperExt).Receive(tuple(bytes))
