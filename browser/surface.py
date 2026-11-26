"""The surface of the browser host (`core/surface.py`): messages to the panel go to the outbox. The tables are not kept:
`Tells` sends the pages the bindings and the state once their tables changed, as TouchDesigner does on a change of
`table_bindings` and `table_state` (`comp/surface.py`), once per frame of the worker runtime."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.mapper.core.messages import bindingsOf, publish

if TYPE_CHECKING:
    from littlelib.midi.mapper.browser.device import Out
    from littlelib.midi.mapper.core.host import Host
    from littlelib.midi.mapper.core.params import Binding
    from littlelib.midi.mapper.core.protocol import ToPage


class BrowserSurface:
    """`page`: a message to every page; `panel`: to the page of the panel alone. The page has one panel: it shows
    both."""

    def __init__(self, outbox: list[Out]):
        self._outbox = outbox

    def bound(self, pages: list[list[Binding]], page: int) -> None:
        """Nothing: `Tells` reads the bindings table of the host."""

    def shown(self, cells: list[list[str]]) -> None:
        """Nothing: `Tells` reads the state table of the host."""

    def send(self, message: ToPage) -> None:
        self._outbox.append({"kind": "page", "message": message})

    def sendPanel(self, message: ToPage) -> None:
        self._outbox.append({"kind": "panel", "message": message})


class Tells:
    """The bindings and state tables the pages were last told of."""

    def __init__(self) -> None:
        self._table: list[list[str]] | None = None
        self._cells: list[list[str]] | None = None

    def publish(self, host: Host) -> None:
        """A page connected: the bindings, then the state (`core/messages.publish`)."""
        publish(host)
        self._table, self._cells = host.table, host.cells

    def tell(self, host: Host) -> None:
        """Sends the bindings when their table changed since the last tell, then the state when its table did."""
        if host.table != self._table:
            self._table = host.table
            host.ports.surface.send(bindingsOf(host))
        if host.cells != self._cells:
            self._cells = host.cells
            host.sendState()
