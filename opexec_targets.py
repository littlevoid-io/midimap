from __future__ import annotations

from littlelib.midi.mapper.mapper import MapperExt
from littlelib.utils.extensions.extensions import requireExtension


def onNameChange(changeOp: OP) -> None:
    requireExtension(parent.Mapper, MapperExt).Bind()


def onPathChange(changeOp: OP) -> None:
    requireExtension(parent.Mapper, MapperExt).Bind()


def onDestroy() -> None:
    """A target owner is going away: bind again once it is gone."""
    run("args[0].Bind()", requireExtension(parent.Mapper, MapperExt), delayFrames=1)
