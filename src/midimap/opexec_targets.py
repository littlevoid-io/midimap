from __future__ import annotations

from midimap.base.extension import requireExtension
from midimap.midimap import MidimapExt


def onNameChange(changeOp: OP) -> None:
    requireExtension(parent.Midimap, MidimapExt).Bind()


def onPathChange(changeOp: OP) -> None:
    requireExtension(parent.Midimap, MidimapExt).Bind()


def onDestroy() -> None:
    """A target owner is going away: bind again once it is gone."""
    run("args[0].Bind()", requireExtension(parent.Midimap, MidimapExt), delayFrames=1)
