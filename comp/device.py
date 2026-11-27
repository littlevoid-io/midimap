"""Device side of the `mapper` COMP, the `Device` port of `core/device.py`: driver, ports (`ports.py`), `Status`,
messages through `midiout` and the clock of TouchDesigner. The driver: `driver.py`; start, readiness and reconnects:
`core/connection.py`; which ports: `core/detection.py`."""
from __future__ import annotations

from collections.abc import Callable, Mapping
from functools import partial
from typing import TYPE_CHECKING

import littlelib.midi.mapper.base.td as td
from littlelib.midi.mapper.base.params import requirePar, setIfChanged
from littlelib.midi.mapper.comp.driver import Driver
from littlelib.midi.mapper.comp.pagepars import LED_PARS
from littlelib.midi.mapper.comp.ports import Ports

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.candidates import Pair
    from littlelib.midi.mapper.drivers.generic import Message
    from littlelib.midi.mapper.drivers.settings import Settings

SYSEX = 0xF0


class Device:
    def __init__(self, ownerComp: COMP):
        self._comp = ownerComp
        self.driver = Driver(ownerComp)
        self._ports = Ports(ownerComp)
        # Messages are sent while `midiout` has its port open.
        self._open = False

    def configure(self, settings: Settings | None) -> bool:
        """Takes the driver `settings` (None: the driver of `Driver`). True when they changed: the device starts
        again. A change of `Inport` or `Outport` restarts it through `parexec_mapper`."""
        return self.driver.configure(settings)

    def chosen(self) -> Pair:
        """`Inport` and `Outport`."""
        return self._ports.chosen()

    def scan(self, then: Callable[[list[str], list[str]], None]) -> None:
        """The MIDI ports TouchDesigner sees, as the menus of `Inport` and `Outport` list them."""
        then(list(td.sysinfo.MIDIInputs), list(td.sysinfo.MIDIOutputs))

    def open(self, ports: Pair, then: Callable[[bool], None]) -> None:
        """Writes `ports` to `table_device`; one frame later, once the MIDI operators followed it, `then`. A port
        they cannot open leaves a warning on its operator."""
        self._ports.open(ports)
        td.run("args[0]()", partial(self._opened, ports, then), delayFrames=1)

    def _opened(self, ports: Pair, then: Callable[[bool], None]) -> None:
        connected, self._open = self._ports.opened(ports)
        then(connected)

    def close(self) -> None:
        """Empties the ports of `table_device`: the MIDI operators close them."""
        self._open = False
        self._ports.close()

    def current(self):
        """The driver in use (`Driver.current`)."""
        return self.driver.current()

    def relative(self) -> bool:
        return self.driver.relative()

    def floors(self) -> Mapping[str, float]:
        """The LED brightness at position 0 per kind: the `Ledmin<kind>` pars."""
        return {kind: float(requirePar(self._comp, name).eval()) for kind, name in LED_PARS.items()}

    def show(self, status: str) -> None:
        setIfChanged(self._comp.par.Status, "val", status)

    def later(self, seconds: float, call: Callable[[], None]) -> None:
        """`call` the frame `seconds` from now at the cook rate of the project."""
        td.run("args[0]()", call, delayFrames=max(1, round(seconds * td.project.cookRate)))

    def now(self) -> float:
        """`absTime.seconds`: the same for every message of a frame."""
        return td.absTime.seconds

    def send(self, messages: list[Message]) -> None:
        """Sends while the port is open: `midiout` raises on a port it could not open."""
        out = self._comp.opex("midiout").asType(td.midioutCHOP)
        for message in messages if self._open else []:
            if message[0] == SYSEX:
                out.sendExclusive(*message[1:-1])
            else:
                out.send(*message)
