"""The ports of what the host keeps for `core` (`docs/dev/architecture.md#host-ports`): its state, the preset files and
the undo stack. The targets and their operators: `ports.py`."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from midimap.core.protocol import Mode

# The texts of the map and the values file of a preset; None: no such file.
Texts = tuple[str | None, str | None]


class Store(Protocol):
    """The state the host keeps for `core`: the map table, the page shown (`Page`, not limited), the page count
    (`Pages`), the current layer (`Layer`, not limited), the current preset (`Preset`), the mode of the panel
    (`Panelmode`), the controls selected on it (`Selected` of `panel`) and the toggles."""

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

    @property
    def mode(self) -> Mode: ...
    @mode.setter
    def mode(self, mode: Mode) -> None: ...

    @property
    def selected(self) -> list[str]: ...
    @selected.setter
    def selected(self, controls: list[str]) -> None: ...

    def cells(self) -> list[list[str]]:
        """The map table: a header and a line per row; empty for a new map."""
        ...

    def fill(self, cells: list[list[str]]) -> None:
        ...

    def flag(self, name: str) -> bool:
        """A toggle of midimap by its par name: `Active`, `Autoreconnect`, `Followclosegaps`, `Followselection`,
        `Builtinpars`, `Changemarks`, `Paneldriveinedit`, `Panelhardwarepositions`, `Panelnetworkaccess`,
        `Panelkeyrequired`, `Undovalues`, `Dropinsequence`, `Encodersteps`."""
        ...

    def number(self, name: str) -> int:
        """A whole number of midimap by its par name: `Encodertogglethreshold`, `Encoderstepthreshold`
        (`core/turns.py`). 0: not set."""
        ...

    def choice(self, name: str) -> str:
        """The item of a menu of midimap by its par name: `Dropoperator` (`core/sections.py`). Empty: not set."""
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
        """False once the host replaced the `Host` that made the steps (an extension reload): they do nothing."""
        ...
