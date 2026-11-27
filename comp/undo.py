"""The undo stack of TouchDesigner as the `History` of the `mapper` COMP (`core/storage.py`); `core/undo.py` commits the
plans onto it."""
from __future__ import annotations

from collections.abc import Callable

import littlelib.midi.mapper.base.td as td


class UndoStack:
    """Steps do something only while `extension` is an extension of the COMP: a reload makes older steps do nothing."""

    def __init__(self, ownerComp: COMP, extension: object):
        self._comp = ownerComp
        self._extension = extension

    def record(self, name: str, restore: Callable[[bool], None]) -> None:
        td.ui.undo.startBlock(name)
        td.ui.undo.addCallback(_restored, restore)
        td.ui.undo.endBlock()

    def live(self) -> bool:
        return any(extension is self._extension for extension in self._comp.extensions)


def _restored(isUndo: bool, restore: Callable[[bool], None]) -> None:
    restore(isUndo)
