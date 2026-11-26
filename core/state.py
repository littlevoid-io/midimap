"""The state of the map on a `Store` (`docs/ports.md`): its rows and the auto group, the page shown, and the current
and the shown layer. Binding them: `mapping.py`."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from littlelib.midi.mapper.core.defaults import defaults
from littlelib.midi.mapper.core.followed import Followed, Saved
from littlelib.midi.mapper.core.layers import joined, layerCount, stepped, within
from littlelib.midi.mapper.core.pages import pageCount
from littlelib.midi.mapper.core.rows import Row, parseMap, toCells

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.holds import Holds
    from littlelib.midi.mapper.core.ports import Owners
    from littlelib.midi.mapper.core.profile import Control
    from littlelib.midi.mapper.core.storage import Store

# The rows of the map and the auto group: what an edit changes and an undo brings back.
State = tuple[list[Row], Saved]


class Rows:
    """`all` are the rows of the map table, read back after each write: an edit writes them and binds at once
    (`changed`), and a load then finds the table `unchanged`. An edit sees `rows` and `auto`: those of the layer
    shown (`docs/layers.md`)."""

    def __init__(self, store: Store, owners: Owners, changed: Callable[[], None], holds: Callable[[], Holds]):
        """`holds`: the layer holds of the device session (`Session.holds`)."""
        self.store = store
        self._changed = changed
        self._holds = holds
        # Every row of the map, of every layer.
        self.all: list[Row] = []
        # The auto group, on the base layer.
        self.followed = Followed(owners)
        # The auto group an edit on another layer sees: none.
        self._none = Followed(owners)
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

    def lens(self) -> tuple[int, int, bool]:
        """`Page`, the layer shown and whether the Shift bindings are live: a change binds the page again."""
        return self.store.page, self.layer(), self.shifted()

    def current(self) -> int:
        """`Layer`, from 1: a pick on the panel and a layer step set it."""
        return max(self.store.layer, 1)

    def pick(self, layer: int) -> None:
        """A pick on the panel: `layer` is current and shown at once, also while a hold is held (`Holds.pick`)."""
        self._holds().pick()
        self.store.layer = layer

    def step(self, step: int) -> None:
        """A layer step (`layer.next`, `layer.previous`): the current layer moves, from 1 to the new layer after the
        last one."""
        self.store.layer = stepped(self.current(), step, self.layers())

    def layers(self) -> int:
        return layerCount(self.all)

    def load(self, controls: list[Control]) -> None:
        """Reads the map table; raises ValueError on an invalid table. An empty table (a new map: no header either)
        gets the default rows of the profile first."""
        if not self.store.cells():
            self.store.fill(toCells(defaults(controls)))
        self.all = parseMap(self.store.cells())
        self.controls = controls

    def unchanged(self) -> bool:
        """True when the map table holds `all`: what an edit wrote and bound."""
        cells = self.store.cells()
        try:
            return bool(cells) and parseMap(cells) == self.all
        except ValueError:
            return False

    def state(self) -> State:
        return list(self.all), self.followed.save()

    def apply(self, state: State) -> None:
        """Makes `state` the map and binds it."""
        rows, saved = state
        self.followed.restore(saved)
        if rows != self.all:
            self._write(rows)
        self._changed()

    def pages(self) -> int:
        return pageCount(self.all + [row for group in self.followed.groups() for row in group.rows])

    def page(self) -> int:
        """`Page`, from 1 to the empty page after the last one."""
        return min(max(self.store.page, 1), self.pages() + 1)

    def _write(self, rows: list[Row]) -> None:
        """Writes `rows` (every layer) to the map table and reads them back."""
        self.store.fill(toCells(rows))
        self.all = parseMap(self.store.cells())
