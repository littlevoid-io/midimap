"""What the pages are told of the host: the `bindings` and `state` messages, at most once each per frame of the host
(`Surface.frame`), and only when they changed. Every host gets them from here; it only reports what `core` cannot
see (`fields.py`) and a page that connected (`publish`)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.mapper.core.messages import bindingsOf, stateOf

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.host import Host
    from littlelib.midi.mapper.core.protocol import Snapshot


class Tells:
    """`ask`: what the pages show may have changed; the end of the frame tells them the bindings when the bindings
    table changed, then the state when the message differs from the last one sent. `state`: the state also unchanged
    (an event the pages answer, a field of the panel)."""

    def __init__(self, host: Host):
        self._host = host
        # The bindings table and the state message the pages got last; None: not told yet.
        self._table: list[list[str]] | None = None
        self._state: Snapshot | None = None
        self._asked = False

    def ask(self) -> None:
        """Asks for a tell at the end of the frame, once per frame."""
        if self._asked:
            return
        self._asked = True
        self._host.ports.surface.frame(self._tell)

    def state(self) -> None:
        """The end of the frame tells the pages the state, also unchanged."""
        self._state = None
        self.ask()

    def publish(self) -> None:
        """A page connected: the end of the frame tells every page the bindings, then the state, also unchanged."""
        self._table = self._state = None
        self.ask()

    def _tell(self) -> None:
        self._asked = False
        host = self._host
        if host.table != self._table:
            self._table = host.table
            host.ports.surface.send(bindingsOf(host))
        state = stateOf(host)
        if state != self._state:
            self._state = state
            host.ports.surface.send(state)
