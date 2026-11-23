from __future__ import annotations

from littlelib.midi.mapper.mapper import MapperExt
from littlelib.utils.extensions.extensions import requireExtension


def onTableChange(dat: DAT) -> None:
    requireExtension(parent.Mapper, MapperExt).Changed(dat.name)
