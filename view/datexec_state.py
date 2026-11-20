from __future__ import annotations

from littlelib.midi.surface.view.view import ViewExt
from littlelib.utils.extensions.extensions import requireExtension


def onTableChange(dat: DAT) -> None:
    requireExtension(parent.View, ViewExt).Send()
