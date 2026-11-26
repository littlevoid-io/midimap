"""The surface port of the mapper (`docs/ports.md`): what the host shows of it besides the device, and the pages of the
panel."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.params import Binding
    from littlelib.midi.mapper.core.protocol import ToPage


class Surface(Protocol):
    """The bindings of each bind and the state table of each flush (TouchDesigner: tables and control pars), the
    messages to the pages, and the end of the frame of the host."""

    def bound(self, pages: list[list[Binding]], page: int) -> None:
        """After a bind: the bindings of every page up to the page shown (`[0]`: page 1), and the page shown."""
        ...

    def shown(self, cells: list[list[str]]) -> None:
        """After a flush: the state table (`stateCells`)."""
        ...

    def send(self, message: ToPage) -> None:
        """Sends a message to every page."""
        ...

    def sendPanel(self, message: ToPage) -> None:
        """Sends a message to the page of the panel only: what a drag over the panel does there."""
        ...

    def frame(self, call: Callable[[], None]) -> None:
        """Calls `call` at the end of the current frame of the host, also while its timeline is paused."""
        ...
