"""The map of the `surface` COMP: the rows of `table_map`, the auto group and the pars they name."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

import littlelib.td as td
from littlelib.midi.surface.comp.files import collapse
from littlelib.midi.surface.comp.followed import Followed, Saved
from littlelib.midi.surface.comp.targets import address, cells, describe, fill, find
from littlelib.midi.surface.core.defaults import defaults
from littlelib.midi.surface.core.pages import bindings, layered, missing, pageCount
from littlelib.midi.surface.core.rows import Row, isAction, parseMap, renamed, toCells
from littlelib.utils.params.params import setIfChanged

if TYPE_CHECKING:
    from littlelib.midi.surface.core.params import Binding, Param
    from littlelib.midi.surface.core.profile import Control

# The rows of the map and the auto group: what an edit changes and an undo brings back.
State = tuple[list[Row], Saved]


class Mapping:
    """New rows are written to `table_map`: `datexec_tables` then loads and binds again. Any other change (the auto
    group lives in memory) calls `changed`. Edits: `comp/edits.py`."""

    def __init__(self, ownerComp: COMP, changed: Callable[[], None]):
        self._comp = ownerComp
        self._changed = changed
        self.rows: list[Row] = []
        self.auto = Followed(ownerComp)
        self.controls: list[Control] = []
        # Par of every parameter target that is found: of the rows (below `Root`), and of the auto-mapped operator.
        self.targets: dict[str, Par] = {}
        self.params: dict[str, Param] = {}
        # The renames (old to new) of the last bind, for the preset files.
        self.renames: dict[str, str] = {}

    def load(self, controls: list[Control]) -> None:
        """Reads `table_map`; raises ValueError on an invalid table. An empty table (a new map: no header either) gets
        the default rows of the profile first."""
        table = self._table()
        if not table.numRows:
            fill(table, toCells(defaults(controls)))
        self.rows = parseMap(cells(table))
        self.controls = controls

    def retarget(self) -> dict[str, str]:
        """Renames the targets whose par was renamed or moved with its owner, in the rows and in `table_map`. The rows
        change at once, so the bind that follows names the new paths; `datexec_tables` then loads the same rows.
        Returns the renames, old to new."""
        root = self.root()
        moved = {name: address(root, par) for name, par in self.targets.items() if par.valid}
        self.auto.retarget(moved)
        rows = renamed(self.rows, moved)
        if rows != self.rows:
            self.rows = rows
            fill(self._table(), toCells(rows))
        return {old: new for old, new in moved.items() if old != new}

    def resolve(self) -> dict[str, Param]:
        """Finds the target pars and lays out the auto group; returns what the mapping needs to know of each target."""
        root = self.root()
        names = {row.target for row in self.rows if not isAction(row.target)}
        offers = self.auto.offers(root)
        found = {name: par for name in names if (par := find(root, name)) is not None}
        self.targets = found | offers
        self.params = params = {name: param for name, par in self.targets.items() if (param := describe(name, par))}
        wanted = [params[name] for name in offers if name in params]
        self.auto.lay(wanted, self.controls, self.rows, bool(self._comp.par.Closegaps.eval()))
        return params

    def paged(self) -> list[list[Binding]]:
        """Binds the rows again: renames moved targets, finds the target pars, sets `Page` and `Pages` and reports the
        targets. Returns the bindings of every page up to the page shown (`[0]`: page 1)."""
        self.renames = self.retarget()
        params = self.resolve()
        page = self.page()
        pages = max(self.pages(), page)
        setIfChanged(self._comp.par.Pages, "val", pages)
        setIfChanged(self._comp.par.Page, "val", page)
        self._report(params)
        return [bindings(self.rows, self.auto.groups(), i, params, self.controls) for i in range(1, pages + 1)]

    def _report(self, params: dict[str, Param]) -> None:
        """Watches the owners of the targets (`opexec_targets`); fills `Missing` and `Automapped`."""
        pars = self._comp.par
        owners = " ".join(sorted({par.owner.path for par in self.targets.values()}))
        setIfChanged(self._comp.opex("opexec_targets").asType(td.opexecuteDAT).par.op, "val", owners)
        setIfChanged(pars.Missing, "val", " ".join(missing(self.rows, params, self.controls)))
        setIfChanged(pars.Automapped, "val", " ".join(group.key for group in self.auto.groups()))

    def collapse(self) -> None:
        """Stores a constant `Mapfile` that is an absolute path inside the project folder relative to it; TouchDesigner
        reads a relative file path from the project folder."""
        collapse(self._comp.par.Mapfile)

    def pages(self) -> int:
        return pageCount(self.rows + [row for group in self.auto.groups() for row in group.rows])

    def page(self) -> int:
        """`Page`, from 1 to the empty page after the last one."""
        return min(max(int(self._comp.par.Page.eval()), 1), self.pages() + 1)

    def bound(self, page: int) -> set[str]:
        """Controls with a live binding on `page`."""
        return {row.control for row, _ in layered(self.rows, self.auto.groups(), page)}

    def poll(self) -> None:
        """Follows the selection of the network editor while `Follow` is on, from the control selected on the map,
        and binds again when the auto-mapped operator changed its pars."""
        followed = bool(self._comp.par.Follow.eval()) and self.auto.track(self.page(), self._selected())
        if followed or self.auto.stale(self.root()):
            self._changed()

    def _selected(self) -> str:
        """The first control in profile order that is selected on the screen map (`Selected` of `view`); empty
        without one."""
        names = self._comp.opex("view").par.Selected.eval().split()
        return next((control.name for control in self.controls if control.name in names), "")

    def state(self) -> State:
        return list(self.rows), self.auto.save()

    def apply(self, state: State) -> None:
        """Makes `state` the map. Nothing happens on a `Mapping` that is not `live` (an old undo step)."""
        if not self.live():
            return
        rows, saved = state
        self.auto.restore(saved)
        if rows != self.rows and fill(self._table(), toCells(rows)):
            self.rows = rows
        else:
            self._changed()

    def live(self) -> bool:
        """False on a `Mapping` whose extension was replaced."""
        return any(getattr(extension, "Map", None) is self for extension in self._comp.extensions)

    def root(self) -> COMP:
        root = self._comp.par.Root.eval()
        return (self._comp.parent() if root is None else root).asType(td.COMP)

    def _table(self) -> tableDAT:
        return self._comp.opex("table_map").asType(td.tableDAT)
