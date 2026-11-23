"""The state of the map of the `surface` COMP: the rows of `table_map` and the auto group, and the page shown. Binding
them: `mapping.py`."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

import littlelib.td as td
from littlelib.midi.surface.comp.followed import Followed, Saved
from littlelib.midi.surface.comp.targets import cells, fill
from littlelib.midi.surface.core.defaults import defaults
from littlelib.midi.surface.core.pages import pageCount
from littlelib.midi.surface.core.rows import Row, parseMap, toCells

if TYPE_CHECKING:
    from littlelib.midi.surface.core.profile import Control

# The rows of the map and the auto group: what an edit changes and an undo brings back.
State = tuple[list[Row], Saved]


class Rows:
    """`rows` are those of `table_map`, read back after each write: an edit writes them and binds at once (`changed`),
    and `datexec_tables` then finds the table `unchanged`."""

    def __init__(self, ownerComp: COMP, changed: Callable[[], None]):
        self._comp = ownerComp
        self._changed = changed
        self.rows: list[Row] = []
        self.auto = Followed(ownerComp)
        self.controls: list[Control] = []

    def load(self, controls: list[Control]) -> None:
        """Reads `table_map`; raises ValueError on an invalid table. An empty table (a new map: no header either) gets
        the default rows of the profile first."""
        table = self._table()
        if not table.numRows:
            fill(table, toCells(defaults(controls)))
        self.rows = parseMap(cells(table))
        self.controls = controls

    def unchanged(self) -> bool:
        """True when `table_map` holds `rows`: what an edit wrote and bound."""
        table = self._table()
        try:
            return bool(table.numRows) and parseMap(cells(table)) == self.rows
        except ValueError:
            return False

    def state(self) -> State:
        return list(self.rows), self.auto.save()

    def apply(self, state: State) -> None:
        """Makes `state` the map and binds it. Nothing happens on a map that is not `live` (an old undo step)."""
        if not self.live():
            return
        rows, saved = state
        self.auto.restore(saved)
        if rows != self.rows:
            self._write(rows)
        self._changed()

    def live(self) -> bool:
        """False on a map whose extension was replaced."""
        return any(getattr(extension, "Map", None) is self for extension in self._comp.extensions)

    def pages(self) -> int:
        return pageCount(self.rows + [row for group in self.auto.groups() for row in group.rows])

    def page(self) -> int:
        """`Page`, from 1 to the empty page after the last one."""
        return min(max(int(self._comp.par.Page.eval()), 1), self.pages() + 1)

    def _write(self, rows: list[Row]) -> None:
        """Writes `rows` to `table_map` and reads them back."""
        table = self._table()
        fill(table, toCells(rows))
        self.rows = parseMap(cells(table))

    def _table(self) -> tableDAT:
        return self._comp.opex("table_map").asType(td.tableDAT)
