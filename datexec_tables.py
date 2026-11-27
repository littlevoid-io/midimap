from __future__ import annotations

from midimap.base.extension import requireExtension
from midimap.midimap import MidimapExt


def onTableChange(dat: DAT) -> None:
    requireExtension(parent.Midimap, MidimapExt).Changed(dat.name)
