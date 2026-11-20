from __future__ import annotations

from littlelib.midi.surface.surface import SurfaceExt
from littlelib.utils.extensions.extensions import requireExtension


def onReceiveMIDI(dat: DAT, rowIndex: int, message: str, channel: int, index: int, value: int, input: bool,
                  bytes: bytes) -> None:
    requireExtension(parent.Surface, SurfaceExt).Receive(tuple(bytes))
