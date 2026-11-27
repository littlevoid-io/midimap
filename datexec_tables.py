from __future__ import annotations

from littlelib.midi.mapper.base.extension import requireExtension
from littlelib.midi.mapper.mapper import MapperExt


def onTableChange(dat: DAT) -> None:
    requireExtension(parent.Mapper, MapperExt).Changed(dat.name)
