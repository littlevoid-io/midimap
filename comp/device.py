"""Device side of the `surface` COMP: ports, start and readiness, reconnects, feedback through `midiout`. The driver:
`driver.py`."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

import littlelib.td as td
from littlelib.midi.surface.comp.driver import Driver
from littlelib.midi.surface.comp.pars import LED_PARS
from littlelib.midi.surface.comp.ports import Ports
from littlelib.utils.params.params import requirePar, setIfChanged

if TYPE_CHECKING:
    from littlelib.midi.surface.core.display import Lines
    from littlelib.midi.surface.core.events import State
    from littlelib.midi.surface.core.profile import Control
    from littlelib.midi.surface.drivers.generic import Message, Report
    from littlelib.midi.surface.drivers.settings import Settings

# Device modes in which the host owns the controls (XL3: DAW Mixer, DAW Control).
HOST_MODES = (1, 2)
SYSEX = 0xF0
# Frames without another device change before the ports open again: a device that is plugged in changes several times.
SETTLE = 30
Load = Callable[[bool], None]


class Device:
    def __init__(self, ownerComp: COMP):
        self._comp = ownerComp
        self.driver = Driver(ownerComp)
        # What the device shows: the states and title lines sent; None: unknown.
        self._sent: dict[str, State] = {}
        self._title: Lines | None = None
        self._started = 0.0
        self._ports = Ports(ownerComp)
        self._text = ""
        # Messages are sent while `midiout` has its port open; input counts and feedback is sent while ready.
        self._open = False
        self.ready = False

    def prepare(self, settings: Settings | None) -> bool:
        """Writes `Inport` and `Outport` to `table_device`, which the MIDI operators read, and takes the driver
        `settings` (None: the driver of `Driver`). True when either changed: the device starts again. Shows the device
        state in `Status` again (after a table error)."""
        changed = self.driver.configure(settings)
        self._status(self._text)
        return self._ports.write() or changed

    def start(self, controls: list[Control]) -> None:
        """Starts or releases the device (`Active`). It is ready once it answered; a driver without a handshake is
        ready at once. A port the MIDI operators cannot open: `device not connected`."""
        self.ready, self._started = False, td.absTime.frame
        self.forget()
        connected, self._open = self._ports.opened()
        driver = self.driver.current()
        if not self._comp.par.Active.eval():
            self.send(driver.stop())
            self._status("off")
            return
        if not connected:
            self._status("device not connected")
            return
        self.send(driver.start(controls, self.driver.relative()))
        self.ready = not driver.HANDSHAKE
        self._status("waiting for the device" if driver.HANDSHAKE else "ready")

    def reconnect(self, load: Load) -> None:
        """A device was connected or disconnected: closes the ports and, `SETTLE` frames after the last change, calls
        `load(True)`, which opens them and starts the device again."""
        self.ready, self._open = False, False
        change = self._ports.close()
        self._status("reconnecting")
        td.run("args[0].reopen(args[1], args[2])", self, change, load, delayFrames=SETTLE)

    def reopen(self, change: int, load: Load) -> None:
        """Calls `load(True)` unless another device change came after `change`."""
        if change == self._ports.changes:
            load(True)

    def report(self, report: Report) -> bool:
        """Applies a device report; True when readiness changed. `daw`, `ready`: the answer to the start message.
        `mode`: the device entered or left its host modes. Reports from the frame of the start are leftovers of an
        earlier session."""
        ready = report.value in HOST_MODES if report.name == "mode" else bool(report.value)
        if td.absTime.frame <= self._started or ready == self.ready:
            return False
        self.ready = ready
        self.forget()
        self._status("ready" if ready else "device left host mode")
        return True

    def forget(self) -> None:
        """The next `show` sends every state and the title again."""
        self._sent, self._title = {}, None

    def show(self, controls: list[Control], states: list[State], positions: list[tuple[str, float]], title: Lines) -> None:
        """Sends what changed since the last call: the states, the `title` lines of the resting display (a driver
        without a display sends none), and the encoder `positions` (control, position)."""
        if not self.ready:
            return
        driver = self.driver.current()
        floors = {kind: float(requirePar(self._comp, name).eval()) for kind, name in LED_PARS.items()}
        messages = driver.feedback(controls, self._sent, states, floors)
        byName = {control.name: control for control in controls}
        for control, position in positions:
            messages += driver.position(byName[control], position)
        if title != self._title:
            messages += driver.title(*title)
        self.send(messages)
        self._sent, self._title = {state.control: state for state in states}, title

    def send(self, messages: list[Message]) -> None:
        """Sends while the port is open: `midiout` raises on a port it could not open."""
        out = self._comp.opex("midiout").asType(td.midioutCHOP)
        for message in messages if self._open else []:
            if message[0] == SYSEX:
                out.sendExclusive(*message[1:-1])
            else:
                out.send(*message)

    def _status(self, text: str) -> None:
        self._text = text
        setIfChanged(self._comp.par.Status, "val", text)
