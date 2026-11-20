from __future__ import annotations

from littlelib.midi.surface.surface import SurfaceExt
from littlelib.utils.extensions.extensions import requireExtension


def onNameChange(changeOp: OP) -> None:
    requireExtension(parent.Surface, SurfaceExt).Bind()


def onPathChange(changeOp: OP) -> None:
    requireExtension(parent.Surface, SurfaceExt).Bind()


def onDestroy() -> None:
    """A target owner is going away: bind again once it is gone."""
    run("args[0].Bind()", requireExtension(parent.Surface, SurfaceExt), delayFrames=1)
