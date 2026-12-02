"""TouchDesigner side of the operators that own map targets (`Owners` of `core/ports.py`): the pars an operator offers,
the operator the network editor shows, owner paths below `Root`. An operator handle is the `OP`."""
from __future__ import annotations

from typing import cast

import midimap.td.base.td as td
from midimap.core.actions import Listed
from midimap.core.ports import Order
from midimap.td.comp.targets import (
    ROOT,
    ParTargets,
    actionOwners,
    actionPar,
    address,
    dialogOrder,
    label,
    ownerPath,
    within,
)

# Built-in pages every operator of a family has (SOPs have none): their pars are not offered.
COMMON = {"COMP": ("Extensions", "Common"), "CHOP": ("Common",), "TOP": ("Common",), "POP": ("Common",),
          "DAT": ("Common",), "MAT": ("Common",)}


def offered(comp: COMP, source: OP) -> list[Par]:
    """Pars of `source` a control can drive (enabled, writable, constant), in `dialogOrder`: its custom pars, and
    with `Builtinpars` of `comp` on then its built-in pars off the pages of `COMMON`."""
    common = COMMON.get(source.family, ())
    pars = source.pars("*") if comp.par.Builtinpars.eval() else source.customPars
    usable = [par for par in pars if par.enable and not par.readOnly and par.mode == td.ParMode.CONSTANT
              and par.page is not None and (par.isCustom or par.page.name not in common)]
    return sorted(usable, key=dialogOrder)


class NetworkOwners:
    """`Owners` on the operators below the root of `targets`; the `midimap` COMP and what is inside it offer nothing."""

    def __init__(self, ownerComp: COMP, targets: ParTargets):
        self._comp = ownerComp
        self._targets = targets

    def current(self) -> object | None:
        """The current operator of the network editor."""
        pane = td.ui.panes.current
        return pane.owner.currentChild if pane is not None and pane.type == td.PaneType.NETWORKEDITOR else None

    def key(self, owner: object) -> str | None:
        source = cast("OP", owner)
        return ownerPath(self._targets.root(), source) if source.valid else None

    def owner(self, key: str) -> object | None:
        root = self._targets.root()
        found = root if key == ROOT else root.op(key)
        return None if found is None or within(self._comp, found) else found

    def offers(self, owner: object) -> dict[str, object]:
        source = cast("OP", owner)
        if within(self._comp, source):
            return {}
        root = self._targets.root()
        return {address(root, par): par for par in offered(self._comp, source)}

    def nested(self, owner: object) -> list[object]:
        return []

    def actions(self) -> list[Listed]:
        """The pulses of the operators of `Actionowners` (`actionPar`), each operator a source by its name."""
        root = self._targets.root()
        return [Listed(address(root, par), label(par), owner.name) for owner in actionOwners(self._comp)
                for par in sorted(filter(actionPar, owner.pars("*")), key=dialogOrder)]

    def present(self, owner: object) -> frozenset[str]:
        root = self._targets.root()
        return frozenset(address(root, par) for par in cast("OP", owner).pars("*"))

    def drivable(self, owner: object) -> bool:
        return bool(offered(self._comp, cast("OP", owner)))

    def inside(self, handle: object) -> bool:
        return within(self._comp, cast("Par", handle).owner)

    def own(self, handle: object) -> str | None:
        par = cast("Par", handle)
        return par.name if par.owner == self._comp else None

    def shown(self, owner: object) -> str:
        page = cast("OP", owner).currentPage
        return "" if page is None else str(page.name)

    def home(self, handle: object) -> tuple[object, str] | None:
        par = cast("Par", handle)
        if within(self._comp, par.owner):
            return None
        return par.owner, "" if par.page is None else str(par.page.name)

    def order(self, handle: object) -> Order:
        return dialogOrder(cast("Par", handle))

    def open(self, handles: list[object]) -> None:
        """A floating parameter dialog per operator (`openParameters`)."""
        pars = [cast("Par", handle) for handle in handles]
        for owner in {par.owner.path: par.owner for par in pars}.values():
            owner.openParameters()
