"""The map of the `surface` COMP: the rows of `table_map`, the auto groups and the pars they name."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

import littlelib.td as td
from littlelib.midi.surface.surface_automap import layout
from littlelib.midi.surface.surface_groups import Groups, Saved
from littlelib.midi.surface.surface_pages import layered, pageCount
from littlelib.midi.surface.surface_rows import Row, isAction, parseMap, toCells
from littlelib.midi.surface.surface_targets import address, cells, describe, fill, find

if TYPE_CHECKING:
    from littlelib.midi.surface.surface_params import Param
    from littlelib.midi.surface.surface_profile import Control

# The rows of the map and the auto groups: what an edit changes and an undo brings back.
State = tuple[list[Row], Saved]


class Mapping:
    """New rows are written to `table_map`: `datexec_tables` then loads and binds again. Any other change (the auto
    groups live in memory) calls `changed`. Edits: `surface_edits`."""

    def __init__(self, ownerComp: COMP, changed: Callable[[], None]):
        self._comp = ownerComp
        self._changed = changed
        self.rows: list[Row] = []
        self.auto = Groups(ownerComp)
        self.controls: list[Control] = []
        # Par of every parameter target that is found: of the rows (below `Root`), and of the auto-mapped operators.
        self.targets: dict[str, Par] = {}

    def load(self, controls: list[Control]) -> None:
        """Reads `table_map`; raises ValueError on an invalid table."""
        self.rows = parseMap(cells(self._table()))
        self.controls = controls

    def retarget(self) -> bool:
        """Renames the targets whose par was renamed or moved with its owner. True when the table was written."""
        root = self.root()
        moved = {name: address(root, par) for name, par in self.targets.items() if par.valid}
        self.auto.retarget(moved)
        rows = [row._replace(target=moved.get(row.target, row.target)) for row in self.rows]
        return rows != self.rows and fill(self._table(), toCells(rows))

    def resolve(self) -> dict[str, Param]:
        """Finds the target pars and lays out the auto groups; returns what the mapping needs to know of each target."""
        root = self.root()
        names = {row.target for row in self.rows if not isAction(row.target)}
        offers = self.auto.offers(root)
        found = {name: par for name in names if (par := find(root, name)) is not None}
        self.targets = found | {name: par for pars in offers.values() for name, par in pars.items()}
        params = {name: param for name, par in self.targets.items() if (param := describe(name, par)) is not None}
        wanted = {key: [params[name] for name in pars if name in params] for key, pars in offers.items()}
        packed = set(offers) if self._comp.par.Closegaps.eval() else self.auto.packed
        self.auto.items = layout(self.auto.items, wanted, self.controls, self.rows, frozenset(packed))
        self.auto.packed = set()
        return params

    def offered(self) -> dict[str, list[Param]]:
        """The parameters each auto group offers, by key."""
        offers = self.auto.offers(self.root())
        return {key: [param for name, par in pars.items() if (param := describe(name, par)) is not None]
                for key, pars in offers.items()}

    def pages(self) -> int:
        return pageCount(self.rows + self.auto.rows())

    def page(self) -> int:
        """`Page`, from 1 to the empty page after the last one."""
        return min(max(int(self._comp.par.Page.eval()), 1), self.pages() + 1)

    def bound(self, page: int) -> set[str]:
        """Controls with a live binding on `page`."""
        return {row.control for row, _ in layered(self.rows, self.auto.items, page)}

    def poll(self) -> None:
        """Follows the selection while `Follow` is on, and binds again when an auto-mapped operator changed its pars
        (`chopexec_poll`, 4 times a second: TouchDesigner has no event for either)."""
        followed = bool(self._comp.par.Follow.eval()) and self.auto.follow(self.page())
        if followed or self.auto.stale(self.root()):
            self._changed()

    def state(self) -> State:
        return list(self.rows), self.auto.save()

    def apply(self, state: State) -> None:
        """Makes `state` the map. Nothing happens on a `Mapping` whose extension was replaced (an old undo step)."""
        if all(getattr(extension, "Map", None) is not self for extension in self._comp.extensions):
            return
        rows, saved = state
        self.auto.restore(saved)
        if rows != self.rows and fill(self._table(), toCells(rows)):
            self.rows = rows
        else:
            self._changed()

    def root(self) -> COMP:
        root = self._comp.par.Root.eval()
        return (self._comp.parent() if root is None else root).asType(td.COMP)

    def _table(self) -> tableDAT:
        return self._comp.opex("table_map").asType(td.tableDAT)
