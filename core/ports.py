"""The ports of the mapper (`docs/ports.md`): what `core` needs of the host it runs in, TouchDesigner or a browser. A
handle of a target or of an operator is opaque to `core`: it only passes back what a port returned. A target handle is
never tested for truth or compared: a par of TouchDesigner is truthy and equal by its value. Operator handles are equal
when they are the same operator."""
from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.params import Param

# The texts of the map and the values file of a preset; None: no such file.
Texts = tuple[str | None, str | None]
# Where the parameter dialog lists a par: owner path, built-in after custom, page index, order, vector index.
Order = tuple[str, bool, int, float, int]


class Store(Protocol):
    """The state of the mapper the host keeps: the map table, the page shown (`Page`, not limited), the page count
    (`Pages`), the current layer (`Layer`, not limited), the current preset (`Preset`) and its toggles."""

    @property
    def page(self) -> int: ...
    @page.setter
    def page(self, page: int) -> None: ...

    @property
    def pages(self) -> int: ...
    @pages.setter
    def pages(self, pages: int) -> None: ...

    @property
    def layer(self) -> int: ...
    @layer.setter
    def layer(self, layer: int) -> None: ...

    @property
    def preset(self) -> str: ...
    @preset.setter
    def preset(self, name: str) -> None: ...

    def cells(self) -> list[list[str]]:
        """The map table: a header and a line per row; empty for a new map."""
        ...

    def fill(self, cells: list[list[str]]) -> None:
        ...

    def flag(self, name: str) -> bool:
        """A toggle of the mapper by its par name: `Followclosegaps`, `Followselection`, `Builtinpars`, `Changemarks`."""
        ...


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
        """The operator at the owner path `key`; None when it is missing or part of the mapper."""
        ...

    def offers(self, owner: object) -> dict[str, object]:
        """The pars of an operator a control can drive, by target, in dialog order; none for the mapper and what is
        inside it."""
        ...

    def present(self, owner: object) -> frozenset[str]:
        """The targets of every par of an operator, also of those it does not offer."""
        ...

    def inside(self, handle: object) -> bool:
        """True for a par of the mapper or of an operator inside it."""
        ...

    def order(self, handle: object) -> Order:
        ...


class Files(Protocol):
    """The preset files (`<name>.map.tsv`, `<name>.values.tsv`): texts by preset name. Each call may raise `OSError`."""

    def names(self) -> list[str]:
        """The file names of the preset folder; none without a folder."""
        ...

    def read(self, name: str) -> Texts:
        ...

    def write(self, name: str, texts: Texts) -> None:
        """Writes the texts that are not None and differ; creates the folder."""
        ...

    def remove(self, name: str) -> None:
        ...

    def move(self, name: str, new: str) -> None:
        """Renames the files of the preset `name` that exist to `new`."""
        ...


class History(Protocol):
    """The undo stack of the host."""

    def record(self, name: str, restore: Callable[[bool], None]) -> None:
        """Adds the step `name`; an undo calls `restore(True)`, a redo `restore(False)`."""
        ...

    def live(self) -> bool:
        """False once the host replaced the mapper that made the steps (an extension reload): they do nothing."""
        ...
