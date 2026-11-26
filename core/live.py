"""What the device and the pages show of the map: the page made live (`bind`), the feedback of each `flush` and the
`state` message. The parts and the entries of the host: `host.py`."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.mapper.core.connection import Connection
from littlelib.midi.mapper.core.display import titleLines
from littlelib.midi.mapper.core.feedback import Feedback
from littlelib.midi.mapper.core.mapping import Mapping
from littlelib.midi.mapper.core.messages import stateOf
from littlelib.midi.mapper.core.session import Session
from littlelib.midi.mapper.core.snapshot import bindingCells

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.ports import Ports
    from littlelib.midi.mapper.core.presetplans import Presets
    from littlelib.midi.mapper.core.profile import Control


class Live:
    """`bind` makes the page shown live, `flush` sends feedback to the device and the state table to the surface.
    `presets` is set by the host (`Host`): its marks light the states."""

    presets: Presets

    def __init__(self, ports: Ports):
        self.ports = ports
        # Every row of the profile, fixed kinds too (the rows of the state table), and its controls with bindings.
        self.profile: list[Control] = []
        self.controls: list[Control] = []
        self.session = Session([])
        self.map = Mapping(ports.store, ports.targets, ports.owners, self.bind, lambda: self.session.holds)
        # `Page`, the layer shown and whether the Shift bindings were live, at the last bind.
        self._lens = (1, 1, False)
        # The handles of the targets of held buttons: a release writes there, also once the map dropped the target.
        self._pressed: dict[str, object] = {}
        # The state table of the last flush and the bindings table of the last bind, for the pages.
        self.cells: list[list[str]] = []
        self.table: list[list[str]] = []
        self.connection = Connection(ports.device, ports.store, self.sendState)
        self.feedback = Feedback(ports.device, lambda: self.connection.ready)

    def bind(self) -> None:
        """Makes the page of `Page` live on the layer shown: session bindings, the surface, then a flush. Another page
        or layer shown than at the last bind, or Shift bindings live or not, sends the pages the state."""
        known = self._pressed | self.map.found
        self._pressed = {name: known[name] for name in self.session.down() if name in known}
        paged, page = self.map.paged(), self.map.page()
        lens, self._lens = self._lens, self.map.lens()
        self.presets.bound()
        self.table = bindingCells(paged)
        self.session.bind(paged[page - 1])
        self.ports.surface.bound(paged, page)
        self._show()
        if self._lens != lens:
            self.sendState()

    def flush(self) -> None:
        """Sends what changed since the last flush, the device title too; binds instead on `moved` or a new `lens`."""
        if self.map.moved() or self.map.lens() != self._lens:
            self.bind()
            return
        self._show()

    def forget(self) -> None:
        """The next flush sends every state and the title to the device again."""
        self.feedback.forget()

    def relight(self) -> None:
        """Sends every state, display text and position again: the LED floors of the device changed."""
        self.forget()
        self.flush()

    def sendState(self) -> None:
        """Sends the `state` message to the pages."""
        self.ports.surface.send(stateOf(self))

    def read(self, target: str) -> float:
        return self.map.targets.read(self.map.found[target])

    def _show(self) -> None:
        states = self.presets.marks.lit(self.session.states(self.read))
        self.cells = self.presets.marks.cells(self.profile, states)
        self.ports.surface.shown(self.cells)
        # The page of the lens is `Page` as the last bind limited it: a flush without a bind keeps it.
        title = titleLines(self.presets.current, self.map.all, self.map.followed.groups(), *self._lens)
        syncs = [] if self.ports.device.relative() else self.session.syncs(states)
        self.feedback.show(self.controls, states, syncs, title)

    def _send(self) -> None:
        """Sends the state while the preset fields are unsent (`Library.unsent`): a preset action, `differs`."""
        if self.presets.unsent():
            self.sendState()
