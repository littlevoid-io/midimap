from __future__ import annotations

from littlelib.midi.surface.surface import SurfaceExt
from littlelib.utils.extensions.extensions import requireExtension


def onOffToOn(channel: Channel, sampleIndex: int, val: float, prev: float) -> None:
    """A tick of `lfo_poll`: 4 per second, while `Follow` is on or an operator is auto-mapped (`Automapped`)."""
    requireExtension(parent.Surface, SurfaceExt).Map.poll()
