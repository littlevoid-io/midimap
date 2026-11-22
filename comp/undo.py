"""Plans of the `surface` COMP applied as steps on the undo stack of TouchDesigner."""
from __future__ import annotations

from typing import TYPE_CHECKING

import littlelib.td as td
from littlelib.utils.params.params import setIfChanged

if TYPE_CHECKING:
    from littlelib.midi.surface.comp.mapping import Mapping
    from littlelib.midi.surface.comp.plans import Plan


class Undo:
    """`commit` applies the plans of `Edits`, `Groups`, `Pages`, `Pins` and `Joins`."""

    def __init__(self, ownerComp: COMP, mapping: Mapping):
        self._comp = ownerComp
        self._map = mapping

    def commit(self, planned: Plan | None) -> None:
        """Applies `planned` and shows its page. When it changes the map or the auto group, undo and redo bring both
        states back, and the page shown before or after it."""
        if planned is None:
            return
        if planned.after != planned.before:
            td.ui.undo.startBlock(planned.name)
            td.ui.undo.addCallback(self._restore, (planned, self._map.page()))
            td.ui.undo.endBlock()
            self._map.apply(planned.after)
        self._show(planned.page)

    def _restore(self, isUndo: bool, step: tuple[Plan, int]) -> None:
        planned, shown = step
        self._map.apply(planned.before if isUndo else planned.after)
        self._show(None if planned.page is None else shown if isUndo else planned.page)

    def _show(self, page: int | None) -> None:
        if page is not None:
            setIfChanged(self._comp.par.Page, "val", page)
