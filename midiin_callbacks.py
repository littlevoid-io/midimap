from __future__ import annotations

from midimap.base.extension import requireExtension
from midimap.midimap import MidimapExt


def onReceiveMIDI(dat: DAT, rowIndex: int, message: str, channel: int, index: int, value: int, input: bool,
                  bytes: bytes) -> None:
    """One device message; a preset action it ran sends the state (`Host.input`)."""
    requireExtension(parent.Midimap, MidimapExt).Receive(tuple(bytes))
