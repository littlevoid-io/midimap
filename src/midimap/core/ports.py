"""The target ports of `core` (`docs/dev/architecture.md#host-ports`): its parameters and their operators in the host it
runs in, TouchDesigner or a browser. A handle of a target or of an operator is opaque to `core`: it only passes back
what a port returned. A target handle is never tested for truth or compared: a par of TouchDesigner is truthy and equal
by its value. Operator handles are equal when they are the same operator. What the host keeps: `storage.py`; the device:
`device.py`; the surface: `surface.py`."""
from __future__ import annotations

from collections.abc import Iterable
from typing import TYPE_CHECKING, NamedTuple, Protocol

if TYPE_CHECKING:
    from midimap.core.actions import Listed
    from midimap.core.device import Device
    from midimap.core.params import Param
    from midimap.core.storage import Files, History, Store
    from midimap.core.surface import Surface

# Where the parameter dialog lists a par: owner path, built-in after custom, page index, order, vector index.
Order = tuple[str, bool, int, float, int]


class Ports(NamedTuple):
    """Every port of the host (`host.py`): what it needs of the program it runs in."""

    store: Store
    targets: Targets
    owners: Owners
    files: Files
    history: History
    device: Device
    surface: Surface


class Targets(Protocol):
    """The parameters the map names: `<owner path>:<par>` below the root of the host."""

    def find(self, names: Iterable[str]) -> dict[str, object]:
        """The handle of each of `names` whose owner and par are found."""
        ...

    def valid(self, handle: object) -> bool:
        """False once the par is gone."""
        ...

    def names(self, handles: Iterable[object]) -> list[str | None]:
        """The name each handle has now (its owner renamed or moved); None for one that is gone."""
        ...

    def describe(self, name: str, handle: object) -> Param | None:
        """The par as the mapping sees it, named `name`; None for a par without a number."""
        ...

    def read(self, handle: object) -> float:
        """The value in par units: a menu index, a toggle 0 or 1."""
        ...

    def write(self, handle: object, value: float) -> bool:
        """Sets the value in par units (a pulse fires above 0); False for a par an expression or an export drives."""
        ...

    def writable(self, handle: object) -> bool:
        """False for a par an expression or an export drives."""
        ...


class Owners(Protocol):
    """The operators that own the targets (`<owner path>` of a target), and where their pars sit."""

    def current(self) -> object | None:
        """The operator the selection follows (Follow); None without one."""
        ...

    def key(self, owner: object) -> str | None:
        """The owner path of an operator, as targets name it and groups are named; None once it is gone."""
        ...

    def owner(self, key: str) -> object | None:
        """The operator at the owner path `key`; None when it is missing or part of midimap."""
        ...

    def offers(self, owner: object) -> dict[str, object]:
        """The pars of an operator a control can drive, by target, in dialog order; none for midimap and what is
        inside it."""
        ...

    def actions(self) -> list[Listed]:
        """The flagged pulses of the sources (`Param.action`), as actions a button can take, in their order. In
        TouchDesigner the pulse pars of the operators of `Actionowners`."""
        ...

    def nested(self, owner: object) -> list[object]:
        """The operators Follow maps after `owner`, in panel order: the folders inside a folder of a page (browser). None
        in TouchDesigner, whose Follow maps the selected operator alone."""
        ...

    def present(self, owner: object) -> frozenset[str]:
        """The targets of every par of an operator, also of those it does not offer."""
        ...

    def drivable(self, owner: object) -> bool:
        """True when the operator has a par a control can drive, also midimap and what is inside it: a drop of it
        is not refused."""
        ...

    def inside(self, handle: object) -> bool:
        """True for a par of midimap or of an operator inside it."""
        ...

    def own(self, handle: object) -> str | None:
        """The name of a par of midimap itself (its action pars bind actions); None for a par of another operator."""
        ...

    def shown(self, owner: object) -> str:
        """The name of the page of an operator that its parameter dialog shows; empty for one without pages."""
        ...

    def home(self, handle: object) -> tuple[object, str] | None:
        """The operator of a par and the name of the page it sits on (empty: none); None for a par of midimap or of
        an operator inside it."""
        ...

    def order(self, handle: object) -> Order:
        ...

    def open(self, handles: list[object]) -> None:
        """Opens the parameter dialog of the operator of each par, once per operator."""
        ...
