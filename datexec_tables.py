from __future__ import annotations

from littlelib.midi.surface.surface import SurfaceExt
from littlelib.utils.extensions.extensions import requireExtension


def onTableChange(dat: DAT) -> None:
    requireExtension(parent.Surface, SurfaceExt).Changed(dat.name)
