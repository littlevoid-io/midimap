from __future__ import annotations

from littlelib.midi.surface.surface import SurfaceExt
from littlelib.midi.surface.view.view import ViewExt
from littlelib.utils.extensions.extensions import requireExtension


def onReceiveMIDI(dat: DAT, rowIndex: int, message: str, channel: int, index: int, value: int, input: bool,
                  bytes: bytes) -> None:
    """One device message. A preset action it ran (`preset.save`) sends the state, as the same action of the page."""
    surface = requireExtension(parent.Surface, SurfaceExt)
    surface.Receive(tuple(bytes))
    if surface.Presets.unsent():
        requireExtension(parent.Surface.opex("view"), ViewExt).Send()
