"""Plans applied as undo steps of a `History` (`docs/ports.md`)."""
from __future__ import annotations

from collections.abc import Callable
from functools import partial
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.mapping import Mapping
    from littlelib.midi.mapper.core.plans import Plan
    from littlelib.midi.mapper.core.storage import History

# Applies a plan with values or a deleted preset, forward (True) or back (`Presets.settle`).
Settle = Callable[["Plan", bool], None]


class Undo:
    """`commit` applies the plans of `Edits`, `Groups`, `Pages`, `Pins`, `Joins` and `Presets`. Steps of a history
    that is no longer `live` do nothing but show their page. A page shown is set in `Page`, then `flush` binds it."""

    def __init__(self, mapping: Mapping, history: History, settle: Settle, send: Callable[[], None],
                 flush: Callable[[], None]):
        self._map = mapping
        self._history = history
        self._settle = settle
        # After an undo or redo: the state reaches the panel also when no table it watches changed.
        self._send = send
        self._flush = flush

    def commit(self, planned: Plan | None) -> None:
        """Applies `planned` and shows its page. When it changes the map, the auto group, values or the current
        preset, or deletes a preset, undo and redo bring each back, and the page shown before or after it."""
        if planned is None:
            return
        if planned.changes():
            self._history.record(planned.name, partial(self._restore, planned, self._map.page()))
            self._apply(planned, True)
        self._show(planned.page)

    def _restore(self, planned: Plan, shown: int, isUndo: bool) -> None:
        self._apply(planned, not isUndo)
        self._show(None if planned.page is None else shown if isUndo else planned.page)
        self._send()

    def _apply(self, planned: Plan, forward: bool) -> None:
        """The state after `planned` (`forward`) or before it; with values or a deleted preset through `settle`."""
        if not self._history.live():
            return
        if planned.values is None and planned.removed is None:
            self._map.apply(planned.after if forward else planned.before)
            return
        self._settle(planned, forward)

    def _show(self, page: int | None) -> None:
        if page is not None:
            self._map.store.page = page
            self._flush()
