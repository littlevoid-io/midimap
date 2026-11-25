"""The host of the mapper on the ports of the program it runs in (`docs/ports.md`): its parts and the live path.
The messages of the panel: `messages.py`."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.mapper.core.clips import Clipboard
from littlelib.midi.mapper.core.display import titleLines
from littlelib.midi.mapper.core.drags import Drags
from littlelib.midi.mapper.core.drops import refusal
from littlelib.midi.mapper.core.editing import Edits
from littlelib.midi.mapper.core.events import Input
from littlelib.midi.mapper.core.feedback import Feedback
from littlelib.midi.mapper.core.groups import Groups
from littlelib.midi.mapper.core.joins import Joins
from littlelib.midi.mapper.core.mapping import Mapping
from littlelib.midi.mapper.core.messages import stateOf
from littlelib.midi.mapper.core.paging import Pages
from littlelib.midi.mapper.core.pinning import Pins
from littlelib.midi.mapper.core.presetplans import Presets
from littlelib.midi.mapper.core.session import Session
from littlelib.midi.mapper.core.snapshot import bindingCells
from littlelib.midi.mapper.core.undo import Undo
from littlelib.midi.mapper.core.writes import acted, applied
from littlelib.midi.mapper.drivers.generic import bySource

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.events import Result
    from littlelib.midi.mapper.core.ports import Ports
    from littlelib.midi.mapper.core.profile import Control
    from littlelib.midi.mapper.drivers.generic import Report
    from littlelib.midi.mapper.drivers.settings import Message


class Host:
    """`bind` makes the page shown live, `apply` writes values and runs actions, `flush` sends feedback to the device
    and the state table to the surface. `map` holds the map; `edits`, `groups`, `pages`, `pins` and `clipboard` plan
    edits, `undo` commits them; `presets`; `drags`: what is dragged over the panel. `take` makes a profile current."""

    def __init__(self, ports: Ports):
        self.ports = ports
        # Every row of the profile, fixed kinds too (the rows of the state table), and its controls with bindings.
        self.profile: list[Control] = []
        self.controls: list[Control] = []
        self._sources: dict[str, Control] = {}
        self.session = Session([])
        self.map = Mapping(ports.store, ports.targets, ports.owners, self.bind, lambda: self.session.holds)
        # The layer shown at the last bind, and whether the Shift bindings were live.
        self._lens = (1, False)
        # The handles of the targets of held buttons: a release writes there, also once the map dropped the target.
        self._pressed: dict[str, object] = {}
        # The state table of the last flush and the bindings table of the last bind, for the pages.
        self.cells: list[list[str]] = []
        self.table: list[list[str]] = []
        self.feedback = Feedback(ports.device)
        self.drags = Drags(ports.surface.sendPanel, lambda items: refusal(self, items))
        self._plan()

    def _plan(self) -> None:
        """The parts that plan edits, and `undo`, which commits them."""
        self.edits = Edits(self.map)
        self.groups = Groups(self.map)
        self.pages = Pages(self.map)
        self.pins = Pins(self.map, self.groups)
        self.presets = Presets(self.map, self.ports.files, self.apply, self.flush)
        self.undo = Undo(self.map, self.ports.history, self.presets.settle, self._send)
        self.clipboard = Clipboard(self.map)
        self.joins = Joins(self.map)

    def take(self, profile: list[Control], controls: list[Control]) -> None:
        """Makes `profile` current: its `controls` get a new session, which keeps the positions of the controls the
        host cannot set."""
        self.profile, self.controls, self._sources = profile, controls, bySource(controls)
        self.session = Session(controls, physical=self.session.physical)

    def bind(self) -> None:
        """Makes the page of `Page` live on the layer shown: session bindings, the surface, then a flush."""
        known = self._pressed | self.map.found
        self._pressed = {name: known[name] for name in self.session.down() if name in known}
        paged, page = self.map.paged(), self.map.page()
        self._lens = (self.map.layer(), self.map.shifted())
        self.presets.bound()
        self.table = bindingCells(paged)
        self.session.bind(paged[page - 1])
        self.ports.surface.bound(paged, page)
        self._show()

    def decode(self, message: Message) -> Input | Report | None:
        """A device message as control input or a report, by the driver in use."""
        return self.ports.device.current().decode(self._sources, message)

    def input(self, event: Input) -> list[str]:
        """Control input of the device; returns the targets skipped."""
        return self.apply(self.session.input(event, self.read))

    def drive(self, control: str, value: float) -> list[str]:
        """A control input from the page (`docs/values.md`), also without a device; returns the targets skipped."""
        return self.apply(self.session.drive(Input(control, value), self.read))

    def apply(self, results: list[Result]) -> list[str]:
        """The one write entry (`docs/values.md`): values in par units to the targets of the current map, actions
        through `Undo.commit`; no undo step for values and layer steps. Returns the targets skipped."""
        skipped = applied(results, self._pressed | self.map.found, self.map.targets, self._act)
        self.flush()
        return skipped

    def poll(self) -> None:
        """A tick of the poll: follows the selection, binds a changed operator, joins new pars, flushes stale marks."""
        self.map.poll(self.map.store.selected)
        self.undo.commit(self.joins.check())
        if self.presets.marks.stale():
            self.flush()

    def flush(self) -> None:
        """Sends what changed since the last flush, the device title too. A moved target binds the page again instead;
        another layer shown or Shift bindings live or not too, and then the pages get the state."""
        layered = (self.map.layer(), self.map.shifted()) != self._lens
        if self.map.moved() or layered:
            self.bind()
            if layered:
                self.sendState()
            return
        self._show()

    def forget(self) -> None:
        """The next flush sends every state and the title to the device again."""
        self.feedback.forget()

    def sendState(self) -> None:
        """Sends the `state` message to the pages."""
        self.ports.surface.send(stateOf(self))

    def read(self, target: str) -> float:
        return self.map.targets.read(self.map.found[target])

    def _show(self) -> None:
        states = self.presets.marks.lit(self.session.states(self.read))
        self.cells = self.presets.marks.cells(self.profile, states)
        self.ports.surface.shown(self.cells)
        title = titleLines(self.presets.current, self.map.all, self.map.followed.groups(), self.map.page(), *self._lens)
        syncs = [] if self.ports.device.relative() else self.session.syncs(states)
        self.feedback.show(self.controls, states, syncs, title)

    def _act(self, name: str) -> None:
        self.undo.commit(acted(name, self.pages, self.presets, self.map))

    def _send(self) -> None:
        """Sends the state while the preset fields are unsent (`Library.unsent`): an undo in the folder only."""
        if self.presets.unsent():
            self.sendState()
