"""`Host`: `core` on the ports of its program (`docs/dev/architecture.md#host-ports`): its parts and entries. What the
device and the pages show: `live.py`; the messages of the pages: `messages.py`."""
from __future__ import annotations

from typing import TYPE_CHECKING

from midimap.core.clips import Clipboard
from midimap.core.drags import Drags
from midimap.core.drops import refusal
from midimap.core.editing import Edits
from midimap.core.events import Action, Input
from midimap.core.gestures import Gestures
from midimap.core.groups import Groups
from midimap.core.joins import Joins
from midimap.core.live import Live
from midimap.core.paging import Pages
from midimap.core.pinning import Pins
from midimap.core.presetplans import Presets
from midimap.core.session import Session
from midimap.core.tells import Tells
from midimap.core.undo import Undo
from midimap.core.writes import acted, applied
from midimap.drivers.driver import bySource
from midimap.drivers.midi import Report

if TYPE_CHECKING:
    from midimap.core.events import Result
    from midimap.core.ports import Ports
    from midimap.core.profile import Control
    from midimap.drivers.midi import Message


class Host(Live):
    """`load` makes a profile and the map current, `connect` makes it live on the device (`start`, `reconnect`:
    `Connection`), `apply` writes values and runs actions; `receive`, `drive`, `act` and `poll` are the entries of the
    device, the page, the program and the poll. `map` holds the map; `edits`, `groups`, `pages`, `pins` and
    `clipboard` plan edits, `undo` commits them; `gestures`: undo of values; `presets`; `drags`: what is dragged over the panel; `tells`: what the
    pages are told. Binding and feedback: `Live`."""

    def __init__(self, ports: Ports):
        super().__init__(ports)
        self.tells = Tells(self)
        self._sources: dict[str, Control] = {}
        self.drags = Drags(ports.surface.sendPanel, lambda items: refusal(self, items))
        self.edits, self.groups, self.pages = Edits(self.map), Groups(self.map), Pages(self.map)
        self.pins, self.clipboard, self.joins = Pins(self.map, self.groups), Clipboard(self.map), Joins(self.map)
        self.presets = Presets(self.map, self.ports.files, self.apply, self.flush)
        self.undo = Undo(self.map, self.ports.history, self.presets.settle, self._send, self.flush)
        self.gestures = Gestures(self, self._run)

    def load(self, profile: list[Control], controls: list[Control]) -> None:
        """Reads the map table (raises ValueError on an invalid one; a new map gets the default rows of `controls`)
        and makes `profile` current (`take`); the device status shows again in place of a note. Binds nothing:
        `connect` does."""
        self.map.load(controls)
        self.take(profile, controls)
        self.connection.clear()

    def connect(self, restart: bool) -> None:
        """Makes the map live: starts the device when `restart` (its ports or driver changed) or while it is not
        ready, else sends it every state again."""
        if restart or not self.connection.ready:
            self.start()
        else:
            self._rebind()

    def start(self) -> None:
        """Opens the ports and starts or releases the device (`Connection.start`), then binds and sends every state."""
        self.connection.start(self.controls, self._rebind)

    def reconnect(self) -> None:
        """A device was connected or disconnected: the device starts again once the changes settled."""
        self.connection.reconnect(self.start)

    def take(self, profile: list[Control], controls: list[Control]) -> None:
        """Makes `profile` current: its `controls` get a new session, which keeps the positions of the controls the
        host cannot set."""
        self.profile, self.controls, self._sources = profile, controls, bySource(controls)
        self.session = Session(controls, physical=self.session.physical)

    def decode(self, message: Message) -> Input | Report | None:
        """A device message as control input or a report, by the driver in use."""
        return self.ports.device.current().decode(self._sources, message)

    def receive(self, message: Message, time: float) -> None:
        """One device message received at `time` (`Device.now`): a report that changes readiness sends every state
        again; control input applies while the device is ready."""
        event = self.decode(message)
        if isinstance(event, Report):
            if self.connection.report(event, time):
                self._rebind()
        elif event is not None and self.connection.ready:
            self.input(event)

    def input(self, event: Input) -> list[str]:
        """Control input of the device, its values an undo step (`Gestures`); returns the targets skipped."""
        return self.gestures.run(self.session.input(event, self.read))

    def drive(self, control: str, value: float) -> list[str]:
        """A control input from the page (`docs/dev/architecture.md#write-path`), also without a device; as `input`."""
        return self.gestures.run(self.session.drive(Input(control, value), self.read))

    def act(self, name: str) -> list[str]:
        """An action the program of the host runs (TouchDesigner: a par of page `Actions`), as a device button does."""
        return self._run([Action(name)])

    def apply(self, results: list[Result]) -> list[str]:
        """The one write entry (`docs/dev/architecture.md#write-path`): values in par units to the targets of the
        current map, actions through `Undo.commit`; no undo step for values (`Gestures` makes them) and layer steps. Returns the targets
        skipped. A pulse written and an action run flash (`Flashes`)."""
        skipped = applied(results, self._pressed | self.map.found, self.map.targets, self._act)
        self.flashes.fire(fired(results))
        self.flush()
        return skipped

    def poll(self) -> None:
        """A poll tick: Follow, a changed operator binds, new pars join, stale marks flush; then `_send`."""
        self.map.poll(self.map.store.selected)
        self.undo.commit(self.joins.check())
        if self.presets.marks.stale():
            self.flush()
        self._send()

    def save(self) -> None:
        """A save of the program of the host: the files of the current preset or of the live state; the pages get the
        note."""
        self.presets.saveProject()
        self.sendState()

    def _run(self, results: list[Result]) -> list[str]:
        """`apply`, then the state while a preset action or a value left the preset fields unsent (`_send`)."""
        skipped = self.apply(results)
        self._send()
        return skipped

    def _rebind(self) -> None:
        """Binds and sends every state, the title and the positions to the device again."""
        self.forget()
        self.bind()

    def _act(self, name: str) -> None:
        self.gestures.close()
        self.undo.commit(acted(name, self.pages, self.presets, self.map))


def fired(results: list[Result]) -> list[str]:
    """The targets `results` fire: a write above 0, an action."""
    return [result.name if isinstance(result, Action) else result.target for result in results
            if isinstance(result, Action) or result.value > 0]
