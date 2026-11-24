"""The state of the map of the `mapper` COMP: the rows of `table_map` and the auto group, and the page and the layer
shown. Binding them: `mapping.py`."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

import littlelib.td as td
from littlelib.midi.mapper.comp.followed import Followed, Saved
from littlelib.midi.mapper.comp.targets import cells, fill
from littlelib.midi.mapper.core.defaults import defaults
from littlelib.midi.mapper.core.layers import joined, layerNames, within
from littlelib.midi.mapper.core.pages import pageCount
from littlelib.midi.mapper.core.rows import Row, parseMap, toCells

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.profile import Control

# The rows of the map and the auto group: what an edit changes and an undo brings back.
State = tuple[list[Row], Saved]


class Rows:
    """`all` are the rows of `table_map`, read back after each write: an edit writes them and binds at once
    (`changed`), and `datexec_tables` then finds the table `unchanged`. An edit sees `rows` and `auto`: those of the
    layer shown (`docs/layers.md`)."""

    def __init__(self, ownerComp: COMP, changed: Callable[[], None], held: Callable[[], str]):
        """`held`: the layer held at the device (empty: none)."""
        self._comp = ownerComp
        self._changed = changed
        self.held = held
        # Every row of the map, of every layer.
        self.all: list[Row] = []
        # The auto group, on the base layer.
        self.followed = Followed(ownerComp)
        # The auto group an edit on another layer sees: none.
        self._none = Followed(ownerComp)
        self.controls: list[Control] = []

    @property
    def rows(self) -> list[Row]:
        """The rows of the layer shown, without their layer cell: what an edit changes (`merged`)."""
        return within(self.all, self.layer())

    @property
    def auto(self) -> Followed:
        """The auto group while the base layer is shown; on another layer one without a group."""
        return self._none if self.layer() else self.followed

    def merged(self, rows: list[Row]) -> list[Row]:
        """Every row of the map, with `rows` (without their layer cell) as those of the layer shown."""
        return joined(self.all, rows, self.layer())

    def layer(self) -> str:
        """The layer shown, on the device too: the layer held at the device, else `Layer` (empty: the base layer)."""
        return self.held() or str(self._comp.par.Layer.eval())

    def layers(self) -> list[str]:
        """The named layers (`layerNames`), the one of `Layer` too."""
        return layerNames(self.controls, self.all, str(self._comp.par.Layer.eval()))

    def load(self, controls: list[Control]) -> None:
        """Reads `table_map`; raises ValueError on an invalid table. An empty table (a new map: no header either) gets
        the default rows of the profile first."""
        table = self._table()
        if not table.numRows:
            fill(table, toCells(defaults(controls)))
        self.all = parseMap(cells(table))
        self.controls = controls

    def unchanged(self) -> bool:
        """True when `table_map` holds `rows`: what an edit wrote and bound."""
        table = self._table()
        try:
            return bool(table.numRows) and parseMap(cells(table)) == self.all
        except ValueError:
            return False

    def state(self) -> State:
        return list(self.all), self.followed.save()

    def apply(self, state: State) -> None:
        """Makes `state` the map and binds it. Nothing happens on a map that is not `live` (an old undo step)."""
        if not self.live():
            return
        rows, saved = state
        self.followed.restore(saved)
        if rows != self.all:
            self._write(rows)
        self._changed()

    def live(self) -> bool:
        """False on a map whose extension was replaced."""
        return any(getattr(extension, "Map", None) is self for extension in self._comp.extensions)

    def pages(self) -> int:
        return pageCount(self.all + [row for group in self.followed.groups() for row in group.rows])

    def page(self) -> int:
        """`Page`, from 1 to the empty page after the last one."""
        return min(max(int(self._comp.par.Page.eval()), 1), self.pages() + 1)

    def _write(self, rows: list[Row]) -> None:
        """Writes `rows` (every layer) to `table_map` and reads them back."""
        table = self._table()
        fill(table, toCells(rows))
        self.all = parseMap(cells(table))

    def _table(self) -> tableDAT:
        return self._comp.opex("table_map").asType(td.tableDAT)
