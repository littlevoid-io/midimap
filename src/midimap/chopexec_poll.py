from __future__ import annotations

from midimap.base.extension import requireExtension
from midimap.midimap import MidimapExt


def onOffToOn(channel: Channel, sampleIndex: int, val: float, prev: float) -> None:
    """A tick of `lfo_poll`: 4 per second (`Host.poll`)."""
    requireExtension(parent.Midimap, MidimapExt).Poll()
