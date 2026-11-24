"""TouchDesigner side of map targets: finding a target's par, describing, reading and writing it, and binding the
control pars of the `mapper` COMP to their targets."""
from __future__ import annotations

from typing import TYPE_CHECKING

import littlelib.td as td
from littlelib.midi.mapper.comp.controls import bindExpression, controlPar
from littlelib.midi.mapper.core.actions import PARAMETER
from littlelib.midi.mapper.core.params import ACTION, Binding, Param
from littlelib.utils.params.params import requirePar, setIfChanged

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.profile import Control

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


def label(par: Par) -> str:
    """Label of a par; a par of a group is named with its component (`Tint Red`)."""
    return par.label if par.subLabel in ("", par.label) else f"{par.label} {par.subLabel}"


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


def bindControls(comp: COMP, controls: list[Control], bindings: list[Binding], targets: dict[str, Par]) -> None:
    """Binds each control par of `comp` to the target of its first binding, so edits of the target reach the
    Parameter Execute DAT of the controls. Unbound controls, actions and pulses become constant 0, without a bind
    expression."""
    first: dict[str, Binding] = {}
    for binding in bindings:
        first.setdefault(binding.control, binding)
    for control in controls:
        par = requirePar(comp, controlPar(control.name))
        binding = first.get(control.name)
        target = targets.get(binding.target) if binding is not None and binding.mode != ACTION else None
        if binding is None or target is None or target.isPulse:
            _release(par, control.name if binding is None else f"{control.name}: {binding.label}")
        else:
            _bind(par, binding, target, control.name)


def _bind(par: Par, binding: Binding, target: Par, control: str) -> None:
    setIfChanged(par, "bindExpr", bindExpression(target.owner.id, target.owner.path, target.name))
    setIfChanged(par, "mode", td.ParMode.BIND)
    setIfChanged(par, "label", f"{control}: {binding.label}")
    setIfChanged(par, "normMin", min(binding.low, binding.high))
    setIfChanged(par, "normMax", max(binding.low, binding.high))


def _release(par: Par, label: str) -> None:
    setIfChanged(par, "mode", td.ParMode.CONSTANT)
    setIfChanged(par, "bindExpr", "")
    setIfChanged(par, "val", 0.0)
    setIfChanged(par, "label", label)


def cells(table: DAT) -> list[list[str]]:
    return [[cell.val for cell in row] for row in table.rows()]


def fill(table: tableDAT, rows: list[list[str]]) -> bool:
    """Writes `rows` into a table when they differ: the changed rows, or the whole table when its shape changed.
    True when written."""
    current = cells(table)
    if current == rows:
        return False
    if [len(row) for row in current] != [len(row) for row in rows]:
        table.clear()
        table.appendRows(rows)
        return True
    for index, row in enumerate(rows):
        if current[index] != row:
            table.replaceRow(index, row)
    return True
