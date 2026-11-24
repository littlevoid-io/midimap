"""The state of the map of the `mapper` COMP: the rows of `table_map` and the auto group, the page shown, and the
current and the shown layer. Binding them: `mapping.py`."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

import littlelib.td as td
from littlelib.midi.mapper.comp.followed import Followed, Saved
from littlelib.midi.mapper.comp.targets import cells, fill
from littlelib.midi.mapper.core.defaults import defaults
from littlelib.midi.mapper.core.layers import joined, layerCount, stepped, within
from littlelib.midi.mapper.core.pages import pageCount
from littlelib.midi.mapper.core.rows import Row, parseMap, toCells
from littlelib.utils.params.params import setIfChanged

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.holds import Holds
    from littlelib.midi.mapper.core.profile import Control

# The rows of the map and the auto group: what an edit changes and an undo brings back.
State = tuple[list[Row], Saved]


class Rows:
    """`all` are the rows of `table_map`, read back after each write: an edit writes them and binds at once
    (`changed`), and `datexec_tables` then finds the table `unchanged`. An edit sees `rows` and `auto`: those of the
    layer shown (`docs/layers.md`)."""

    def __init__(self, ownerComp: COMP, changed: Callable[[], None], holds: Callable[[], Holds]):
        """`holds`: the layer holds of the device session (`Session.holds`)."""
        self._comp = ownerComp
        self._changed = changed
        self._holds = holds
        # Every row of the map, of every layer.
        self.all: list[Row] = []
        # The auto group, on the base layer.
        self.followed = Followed(ownerComp)
        # The auto group an edit on another layer sees: none.
        self._none = Followed(ownerComp)
        self.controls: list[Control] = []

    @property
    def rows(self) -> list[Row]:
        """The rows of the layer shown, as rows of layer 1: what an edit changes (`merged`)."""
        return within(self.all, self.layer())

    @property
    def auto(self) -> Followed:
        """The auto group while the base layer is shown; on another layer one without a group."""
        return self.followed if self.layer() == 1 else self._none

    def merged(self, rows: list[Row]) -> list[Row]:
        """Every row of the map, with `rows` (rows of layer 1) as those of the layer shown."""
        return joined(self.all, rows, self.layer())

    def layer(self) -> int:
        """The layer shown, on the device too (`docs/layers.md#shown-layer`): that of the active hold (`Holds.shown`),
        else `current`. A layer past the last one has no rows yet."""
        return self._holds().shown(self.current(), self.layers() + 1)

    def shifted(self) -> bool:
        """True while Shift Layer is the active hold: the Shift bindings are live."""
        return self._holds().shifted

    def current(self) -> int:
        """`Layer`, from 1: a pick on the panel and a layer step set it."""
        return max(int(self._comp.par.Layer.eval()), 1)

    def pick(self, layer: int) -> None:
        """A pick on the panel: `layer` is current and shown at once, also while a hold is held (`Holds.pick`)."""
        self._holds().pick()
        setIfChanged(self._comp.par.Layer, "val", layer)

    def step(self, step: int) -> None:
        """A layer step (`layer.next`, `layer.previous`): the current layer moves, from 1 to the new layer after the
        last one."""
        setIfChanged(self._comp.par.Layer, "val", stepped(self.current(), step, self.layers()))

    def layers(self) -> int:
        return layerCount(self.all)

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
