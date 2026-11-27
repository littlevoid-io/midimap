from __future__ import annotations

from midimap.td.base.extension import requireExtension
from midimap.td.midimap import MidimapExt


def onTableChange(dat: DAT) -> None:
    requireExtension(parent.Midimap, MidimapExt).Changed(dat.name)
