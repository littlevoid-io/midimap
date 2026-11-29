"""Device side of the `midimap` COMP, the `Device` port of `core/device.py`: driver, ports (`ports.py`), `Status`,
messages through `midiout` and the clock of TouchDesigner. The driver: `driver.py`; start, readiness and reconnects:
`core/connection.py`; which ports: `core/detection.py`."""
from __future__ import annotations

from collections.abc import Callable, Mapping
from functools import partial
from typing import TYPE_CHECKING

import midimap.td.base.td as td
from midimap.td.base.params import requirePar, setIfChanged
from midimap.td.comp.driver import Driver
from midimap.td.comp.pagepars import LED_PARS
from midimap.td.comp.ports import Ports

if TYPE_CHECKING:
    from midimap.core.candidates import Pair
    from midimap.drivers.midi import Message
    from midimap.drivers.settings import Settings

SYSEX = 0xF0


class Device:
    """`seek`: chooses the driver of `auto` again (`MidimapExt`)."""

    def __init__(self, ownerComp: COMP, seek: Callable[[], None]):
        self._comp = ownerComp
        self._seek = seek
        self.driver = Driver(ownerComp)
        self._ports = Ports(ownerComp)
        # Messages are sent while `midiout` has its port open.
        self._open = False

    def configure(self, settings: Settings | None) -> bool:
        """Takes the driver `settings` (None: the driver of `Driver`). True when they changed: the device starts
        again. A change of `Inport` or `Outport` restarts it through `parexec_midimap`."""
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

    def missing(self) -> bool:
        return self.driver.missing()

    def seek(self) -> None:
        self._seek()

    def floors(self) -> Mapping[str, float]:
        """The LED brightness at position 0 per kind: the `Ledmin<kind>` pars (default: the floor of the driver in
        use); a kind without a par (only a project driver lights it): the driver's floor."""
        pars = {kind: float(requirePar(self._comp, name).eval()) for kind, name in LED_PARS.items()}
        return {**self.current().FLOORS, **pars}

    def show(self, status: str) -> None:
        setIfChanged(self._comp.par.Status, "val", status)

    def later(self, seconds: float, call: Callable[[], None]) -> None:
        """`call` the frame `seconds` from now at the cook rate of the project."""
        td.run("args[0]()", call, delayFrames=max(1, round(seconds * td.project.cookRate)))

    def now(self) -> float:
        """`absTime.seconds`: the same for every message of a frame."""
        return td.absTime.seconds

    def send(self, messages: list[Message]) -> None:
        """Sends while the port is open. `midiout` raises once its port is gone (the device was unplugged; the device
        change follows about 2 s later): nothing more is sent until the ports open again."""
        out = self._comp.opex("midiout").asType(td.midioutCHOP)
        try:
            for message in messages if self._open else []:
                if message[0] == SYSEX:
                    out.sendExclusive(*message[1:-1])
                else:
                    out.send(*message)
        except td.tdError:
            self._open = False
