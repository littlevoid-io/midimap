"""Plans of the `surface` COMP applied as steps on the undo stack of TouchDesigner."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

import littlelib.td as td
from littlelib.utils.params.params import setIfChanged

if TYPE_CHECKING:
    from littlelib.midi.surface.comp.mapping import Mapping, State
    from littlelib.midi.surface.comp.plans import Plan

# Applies the map, target values and the current preset (None: it stays) of a recall or a reset (`Presets.settle`).
Settle = Callable[["State", dict[str, str], "str | None"], None]


class Undo:
    """`commit` applies the plans of `Edits`, `Groups`, `Pages`, `Pins`, `Joins` and `Presets`."""

    def __init__(self, ownerComp: COMP, mapping: Mapping, settle: Settle):
        self._comp = ownerComp
        self._map = mapping
        self._settle = settle

    def commit(self, planned: Plan | None) -> None:
        """Applies `planned` and shows its page. When it changes the map, the auto group, values or the current
        preset, undo and redo bring each back, and the page shown before or after it."""
        if planned is None:
            return
        if planned.changes():
            td.ui.undo.startBlock(planned.name)
            td.ui.undo.addCallback(self._restore, (planned, self._map.page()))
            td.ui.undo.endBlock()
            self._apply(planned, True)
        self._show(planned.page)

    def _restore(self, isUndo: bool, step: tuple[Plan, int]) -> None:
        planned, shown = step
        self._apply(planned, not isUndo)
        self._show(None if planned.page is None else shown if isUndo else planned.page)

    def _apply(self, planned: Plan, forward: bool) -> None:
        """The state after `planned` (`forward`) or before it; with values through `settle`."""
        state = planned.after if forward else planned.before
        if planned.values is None:
            self._map.apply(state)
            return
        self._settle(state, planned.values[forward], None if planned.preset is None else planned.preset[forward])

    def _show(self, page: int | None) -> None:
        if page is not None:
            setIfChanged(self._comp.par.Page, "val", page)
