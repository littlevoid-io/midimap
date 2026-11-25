"""Device side of the `mapper` COMP, the `Device` port of `core/device.py`: ports, start and readiness, reconnects,
messages through `midiout`. The driver: `driver.py`; what the device is sent: `core/feedback.py`."""
from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import TYPE_CHECKING

import littlelib.td as td
from littlelib.midi.mapper.comp.driver import Driver
from littlelib.midi.mapper.comp.pagepars import LED_PARS
from littlelib.midi.mapper.comp.ports import Ports
from littlelib.utils.params.params import requirePar, setIfChanged

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.profile import Control
    from littlelib.midi.mapper.drivers.generic import Message, Report
    from littlelib.midi.mapper.drivers.settings import Settings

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
        self._status("ready" if ready else "device left host mode")
        return True

    def current(self):
        """The driver in use (`Driver.current`)."""
        return self.driver.current()

    def relative(self) -> bool:
        return self.driver.relative()

    def floors(self) -> Mapping[str, float]:
        """The LED brightness at position 0 per kind: the `Ledmin<kind>` pars."""
        return {kind: float(requirePar(self._comp, name).eval()) for kind, name in LED_PARS.items()}

    def status(self) -> str:
        return self._comp.par.Status.eval()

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
