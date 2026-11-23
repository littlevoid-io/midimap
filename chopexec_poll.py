from __future__ import annotations

from littlelib.midi.surface.surface import SurfaceExt
from littlelib.midi.surface.view.view import ViewExt
from littlelib.utils.extensions.extensions import requireExtension


def onOffToOn(channel: Channel, sampleIndex: int, val: float, prev: float) -> None:
    """A tick of `lfo_poll`: 4 per second. A change of `differs` it found sends the state."""
    surface = requireExtension(parent.Surface, SurfaceExt)
    surface.Poll()
    if surface.Presets.unsent():
        requireExtension(parent.Surface.opex("view"), ViewExt).Send()
