"""TouchDesigner side of map targets (`Targets` of `core/ports.py`): finding a target's par below `Root` of the `mapper`
COMP, naming, describing, reading and writing it. A handle is the `Par`. Their operators: `owners.py`."""
from __future__ import annotations

from collections.abc import Iterable
from typing import cast

import littlelib.midi.mapper.base.td as td
from littlelib.midi.mapper.core.actions import PARAMETER
from littlelib.midi.mapper.core.params import Param

# Owner path of a target on the root COMP itself.
ROOT = "."


def find(root: COMP, target: str) -> Par | None:
    """The par of a target `<owner path below root>:<par>`; None when the owner or the par is missing."""
    owner, _, name = target.rpartition(PARAMETER)
    host = root if owner in ("", ROOT) else root.op(owner)
    return None if host is None else getattr(host.par, name, None)


def ownerPath(root: COMP, owner: OP) -> str:
    """Owner path of a target, relative to `root`."""
    return ROOT if owner == root else owner.path.removeprefix(root.path + "/")


def address(root: COMP, par: Par) -> str:
    """The target that names `par` below `root`."""
    return ownerPath(root, par.owner) + PARAMETER + par.name


def dialogOrder(par: Par) -> tuple[str, bool, int, float, int]:
    """Sort key: pars by owner, then custom pars before built-in ones, each as the parameter dialog lists them."""
    return par.owner.path, not par.isCustom, par.page.index, par.order, par.vecIndex


def within(comp: COMP, owner: OP) -> bool:
    """True when `owner` is `comp` or inside it."""
    return owner == comp or owner.path.startswith(comp.path + "/")


def actionOwners(comp: COMP) -> list[OP]:
    """The operators of `Actionowners` of the mapper `comp`, outside it: their pulses are actions (`actionPar`)."""
    return [owner for owner in comp.par.Actionowners.evalOPs() if not within(comp, owner)]


def actionPar(par: Par) -> bool:
    """True for a pulse an action owner lists: a custom one; on an operator other than a COMP a built-in one too."""
    return par.isPulse and par.page is not None and (par.isCustom or not par.owner.isCOMP)


def label(par: Par) -> str:
    """Label of a par; a par of a group is named with its component (`Tint Red`). A built-in par alone in its group
    has its name as component: left out."""
    alone = len(par.tuplet) < 2 or par.subLabel in ("", par.label)
    return par.label if alone else f"{par.label} {par.subLabel}"


def describe(target: str, par: Par) -> Param | None:
    """`par` as the mapping sees it; None for pars without a number (strings, operators)."""
    page = par.page.name if par.page is not None else ""
    if par.isMenu:
        labels = tuple(par.menuLabels)
        return Param(target, label(par), "menu", 0.0, float(max(len(labels) - 1, 0)), labels, page)
    if par.isPulse:
        return Param(target, label(par), "pulse", group=page)
    if par.isMomentary:
        return Param(target, label(par), "momentary", group=page)
    if par.isToggle:
        return Param(target, label(par), "toggle", group=page)
    if not par.isNumber:
        return None
    style = "int" if par.isInt else "float"
    return Param(target, label(par), style, float(par.normMin), float(par.normMax), group=page)


def read(par: Par) -> float:
    return float(par.menuIndex if par.isMenu else par.eval())


def writable(par: Par) -> bool:
    """False for a par driven by an expression or an export."""
    return par.mode in (td.ParMode.CONSTANT, td.ParMode.BIND)


def write(par: Par, value: float) -> bool:
    """Sets a target in par units (a menu index, a toggle 0/1; a pulse fires above 0). Pars driven by an expression or
    an export are left alone: False."""
    if not writable(par):
        return False
    if par.isPulse:
        if value > 0:
            par.pulse()
    elif par.isMenu:
        par.menuIndex = int(value)
    else:
        par.val = bool(value) if par.isToggle or par.isMomentary else int(value) if par.isInt else value
    return True


class ParTargets:
    """`Targets` on the pars below `Root` (empty: the parent of the mapper)."""

    def __init__(self, ownerComp: COMP):
        self._comp = ownerComp

    def root(self) -> COMP:
        root = self._comp.par.Root.eval()
        return (self._comp.parent() if root is None else root).asType(td.COMP)

    def find(self, names: Iterable[str]) -> dict[str, object]:
        root = self.root()
        return {name: par for name in names if (par := find(root, name)) is not None}

    def valid(self, handle: object) -> bool:
        return cast("Par", handle).valid

    def names(self, handles: Iterable[object]) -> list[str | None]:
        root, pars = self.root(), [cast("Par", handle) for handle in handles]
        return [address(root, par) if par.valid else None for par in pars]

    def describe(self, name: str, handle: object) -> Param | None:
        """`describe`; a pulse of an operator of `Actionowners` is an action (`actionPar`, `Param.action`)."""
        par = cast("Par", handle)
        found = describe(name, par)
        if found is None or not (actionPar(par) and par.owner in actionOwners(self._comp)):
            return found
        return found._replace(action=True)

    def read(self, handle: object) -> float:
        return read(cast("Par", handle))

    def write(self, handle: object, value: float) -> bool:
        return write(cast("Par", handle), value)

    def writable(self, handle: object) -> bool:
        return writable(cast("Par", handle))
