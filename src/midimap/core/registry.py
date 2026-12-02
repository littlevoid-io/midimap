"""Targets and their operators in memory (`ports.py`: `Targets`, `Owners`), for the tests and for a host without
TouchDesigner: a handle is a `Parameter`, an operator an `Owner`. The other ports: `memory.py`."""
from __future__ import annotations

from collections.abc import Iterable
from typing import cast

from midimap.core.actions import PARAMETER, Listed
from midimap.core.params import Param
from midimap.core.ports import Order

# How the mapping sees a par by default: a float over 0..1.
FLOAT = Param("", "", "float")


class Owner:
    """An operator: its owner path below the root (`.`: the root itself) and its pars in dialog order. `inside`: part
    of midimap, whose pars no drop binds. `shown`: the page its parameter dialog shows (the group of a shape)."""

    def __init__(self, path: str, values: dict[str, float] | None = None, inside: bool = False):
        self.path, self.inside, self.shown = path, inside, ""
        self.pars = {name: Parameter(self, name, value) for name, value in (values or {}).items()}


class Parameter:
    """A par: its value in par units and how the mapping sees it (`shape`, its target aside; None: a par without a
    number). `offered`: a control can drive it (Follow, a group); `driven`: an expression drives it."""

    def __init__(self, owner: Owner, name: str, value: float = 0.0, shape: Param | None = FLOAT):
        self.owner, self.name, self.value, self.shape = owner, name, value, shape
        self.offered, self.driven = True, False


class Registry:
    """`owners`: the operators that exist; a par is gone with its owner or once its owner lost it. `selected`: the
    operator the selection follows. `midimap`: the midimap COMP, whose action pars bind actions. `opened`: the
    operators whose parameter dialog was opened, in order, once per operator and call."""

    def __init__(self) -> None:
        self.owners: list[Owner] = []
        self.selected: Owner | None = None
        self.midimap: Owner | None = None
        self.opened: list[Owner] = []

    def add(self, path: str, values: dict[str, float] | None = None, inside: bool = False) -> Owner:
        owner = Owner(path, values, inside)
        self.owners.append(owner)
        return owner

    def find(self, names: Iterable[str]) -> dict[str, object]:
        owners = {owner.path: owner for owner in self.owners}
        found: dict[str, object] = {}
        for name in names:
            path, _, par = name.rpartition(PARAMETER)
            owner = owners.get(path)
            if owner is not None and par in owner.pars:
                found[name] = owner.pars[par]
        return found

    def valid(self, handle: object) -> bool:
        par = cast("Parameter", handle)
        return par.owner in self.owners and par.owner.pars.get(par.name) is par

    def names(self, handles: Iterable[object]) -> list[str | None]:
        return [_name(handle) if self.valid(handle) else None for handle in handles]

    def describe(self, name: str, handle: object) -> Param | None:
        par = cast("Parameter", handle)
        return None if par.shape is None else par.shape._replace(target=name, label=par.shape.label or par.name)

    def read(self, handle: object) -> float:
        return cast("Parameter", handle).value

    def write(self, handle: object, value: float) -> bool:
        """As TouchDesigner sets a par: a menu index and an int truncated, a toggle 0 or 1; a pulse keeps no value."""
        par = cast("Parameter", handle)
        if par.driven:
            return False
        style = "float" if par.shape is None else par.shape.style
        if style != "pulse":
            par.value = _stored(style, value)
        return True

    def writable(self, handle: object) -> bool:
        return not cast("Parameter", handle).driven

    def current(self) -> object | None:
        return self.selected

    def key(self, owner: object) -> str | None:
        return owner.path if isinstance(owner, Owner) and owner in self.owners else None

    def owner(self, key: str) -> object | None:
        return next((owner for owner in self.owners if owner.path == key and not owner.inside), None)

    def offers(self, owner: object) -> dict[str, object]:
        source = cast("Owner", owner)
        if source.inside:
            return {}
        return {_name(par): par for par in source.pars.values() if par.offered and not par.driven}

    def nested(self, owner: object) -> list[object]:
        return []

    def actions(self) -> list[Listed]:
        """The pars whose shape is an action, of the operators outside midimap; source: the group of the shape, else
        the owner path."""
        pars = [par for owner in self.owners if not owner.inside for par in owner.pars.values()]
        return [Listed(_name(par), par.shape.label or par.name, par.shape.group or par.owner.path)
                for par in pars if par.shape is not None and par.shape.action]

    def present(self, owner: object) -> frozenset[str]:
        return frozenset(_name(par) for par in cast("Owner", owner).pars.values())

    def drivable(self, owner: object) -> bool:
        return any(par.offered and not par.driven for par in cast("Owner", owner).pars.values())

    def inside(self, handle: object) -> bool:
        return cast("Parameter", handle).owner.inside

    def own(self, handle: object) -> str | None:
        par = cast("Parameter", handle)
        return par.name if self.midimap is not None and par.owner is self.midimap else None

    def shown(self, owner: object) -> str:
        return cast("Owner", owner).shown

    def home(self, handle: object) -> tuple[object, str] | None:
        par = cast("Parameter", handle)
        return None if par.owner.inside else (par.owner, "" if par.shape is None else par.shape.group)

    def order(self, handle: object) -> Order:
        par = cast("Parameter", handle)
        return par.owner.path, False, 0, float(list(par.owner.pars).index(par.name)), 0

    def open(self, handles: list[object]) -> None:
        self.opened += dict.fromkeys(cast("Parameter", handle).owner for handle in handles)


def _stored(style: str, value: float) -> float:
    if style in ("int", "menu"):
        return float(int(value))
    return float(bool(value)) if style in ("toggle", "momentary") else value


def _name(handle: object) -> str:
    par = cast("Parameter", handle)
    return f"{par.owner.path}{PARAMETER}{par.name}"
