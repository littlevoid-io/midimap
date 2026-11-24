"""The map of the `mapper` COMP: the pars the rows and the auto group name, and their bindings per page. The rows,
the auto group and the page shown: `rows.py`."""
from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING

import littlelib.td as td
from littlelib.midi.mapper.comp.files import collapse
from littlelib.midi.mapper.comp.rows import Rows
from littlelib.midi.mapper.comp.targets import address, describe, find
from littlelib.midi.mapper.core.actions import isAction
from littlelib.midi.mapper.core.layers import within
from littlelib.midi.mapper.core.pages import bindings, composed, layered, missing
from littlelib.midi.mapper.core.rows import renamed
from littlelib.utils.params.params import setIfChanged

if TYPE_CHECKING:
    from collections.abc import Callable

    from littlelib.midi.mapper.core.params import Binding, Param
    from littlelib.midi.mapper.core.rows import Row


class Mapping(Rows):
    """Binds the rows and the auto group: `paged` finds the target pars and returns the bindings of every page. Edits:
    `comp/edits.py`."""

    def __init__(self, ownerComp: COMP, changed: Callable[[], None], held: Callable[[], str]):
        super().__init__(ownerComp, changed, held)
        # Par of every parameter target that is found: of the rows (below `Root`), and of the auto-mapped operator.
        self.targets: dict[str, Par] = {}
        self.params: dict[str, Param] = {}
        # The renames (old to new) of the last bind, for the preset files.
        self.renames: dict[str, str] = {}

    def retarget(self) -> dict[str, str]:
        """Renames the targets whose par was renamed or moved with its owner, in the rows and in `table_map`. The rows
        change at once, so the bind that follows names the new paths; `datexec_tables` then finds the table unchanged.
        Returns the renames, old to new."""
        root = self.root()
        moved = {name: address(root, par) for name, par in self.targets.items() if par.valid}
        self.followed.retarget(moved)
        rows = renamed(self.all, moved)
        if rows != self.all:
            self._write(rows)
        return {old: new for old, new in moved.items() if old != new}

    def moved(self) -> bool:
        """True when a target par is gone or its owner was renamed or moved: a bind is due. `opexec_targets` can miss a
        rename (e.g. a rename of the parent and back); the control par that lost its target still flushes."""
        root = self.root()
        return any(not par.valid or address(root, par) != name for name, par in self.targets.items())

    def resolve(self) -> dict[str, Param]:
        """Finds the target pars and lays out the auto group; returns what the mapping needs to know of each target."""
        root = self.root()
        names = {row.target for row in self.all if not isAction(row.target)}
        offers = self.followed.offers(root)
        found = {name: par for name in names if (par := find(root, name)) is not None}
        self.targets = found | offers
        self.params = params = {name: param for name, par in self.targets.items() if (param := describe(name, par))}
        wanted = [params[name] for name in offers if name in params]
        base = within(self.all, "")
        self.followed.lay(wanted, self.controls, base, bool(self._comp.par.Followclosegaps.eval()))
        return params

    def paged(self) -> list[list[Binding]]:
        """Binds the rows again: renames moved targets, finds the target pars, sets `Page` and `Pages` and reports the
        targets. Returns the bindings of every page up to the page shown (`[0]`: page 1), on the layer shown."""
        self.renames = self.retarget()
        params = self.resolve()
        page = self.page()
        pages = max(self.pages(), page)
        setIfChanged(self._comp.par.Pages, "val", pages)
        setIfChanged(self._comp.par.Page, "val", page)
        self._report(params)
        layer, groups = self.layer(), self.followed.groups()
        return [bindings(self.all, groups, i, params, self.controls, layer) for i in range(1, pages + 1)]

    def _report(self, params: dict[str, Param]) -> None:
        """Watches the owners of the targets (`opexec_targets`); fills `Unbound` and `Followedoperator`."""
        pars = self._comp.par
        owners = " ".join(sorted({par.owner.path for par in self.targets.values()}))
        setIfChanged(self._comp.opex("opexec_targets").asType(td.opexecuteDAT).par.op, "val", owners)
        setIfChanged(pars.Unbound, "val", " ".join(missing(self.all, params, self.controls)))
        setIfChanged(pars.Followedoperator, "val", " ".join(group.key for group in self.followed.groups()))

    def onLayer(self, page: int) -> list[Row]:
        """The live rows of `page` on the layer shown, base rows that fall through included (`composed`)."""
        return [row for row, _ in composed(self.all, self.followed.groups(), page, self.layer())]

    @property
    def layerMenu(self) -> SimpleNamespace:
        """The items of the menu `Layer` (its `menuSource`): the named layers."""
        layers = self.layers()
        return SimpleNamespace(menuNames=layers, menuLabels=layers)

    def collapse(self) -> None:
        """Stores a constant `Mapfile` that is an absolute path inside the project folder relative to it; TouchDesigner
        reads a relative file path from the project folder."""
        collapse(self._comp.par.Mapfile)

    def bound(self, page: int) -> set[str]:
        """Controls with a live binding on `page` of the layer shown (rows an edit sees)."""
        return {row.control for row, _ in layered(self.rows, self.auto.groups(), page)}

    def poll(self) -> None:
        """Follows the selection of the network editor while `Followselection` is on, from the control selected on the
        panel, and binds again when the auto-mapped operator changed its pars."""
        followed = bool(self._comp.par.Followselection.eval()) and self.followed.track(self.page(), self._selected())
        if followed or self.followed.stale(self.root()):
            self._changed()

    def _selected(self) -> str:
        """The first control in profile order that is selected on the panel (`Selected` of `panel`); empty
        without one."""
        names = self._comp.opex("panel").par.Selected.eval().split()
        return next((control.name for control in self.controls if control.name in names), "")

    def root(self) -> COMP:
        root = self._comp.par.Root.eval()
        return (self._comp.parent() if root is None else root).asType(td.COMP)
