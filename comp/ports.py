"""MIDI ports of the `mapper` COMP: the ports set by hand (`Inport`, `Outport`), `table_device`, which `midiin` and
`midiout` read, whether they opened the ports, and the ports open (`Inportused`, `Outportused`)."""
from __future__ import annotations

from typing import TYPE_CHECKING

import littlelib.midi.mapper.base.td as td
from littlelib.midi.mapper.base.params import setIfChanged
from littlelib.midi.mapper.comp.tables import fill

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.candidates import Pair

DEVICE_HEADER = ("id", "indevice", "outdevice", "definition", "channel")
# The MIDI operator of each port, in the order of a pair: in, out.
OPERATORS = ("midiin", "midiout")
NONE: Pair = ("", "")


class Ports:
    def __init__(self, ownerComp: COMP):
        self._comp = ownerComp

    def chosen(self) -> Pair:
        return self._comp.par.Inport.eval(), self._comp.par.Outport.eval()

    def open(self, ports: Pair) -> None:
        """Writes `ports` to `table_device`: the MIDI operators open them."""
        self._fill(ports)

    def close(self) -> None:
        """Empties the ports of `table_device` for a device change; none is shown open."""
        self._fill(NONE)
        self._show(NONE)

    def opened(self, ports: Pair) -> tuple[bool, bool]:
        """Whether the MIDI operators opened every port of `ports` that is set, and the out port; shows those open. A
        port they cannot open leaves a warning on its operator."""
        opened = [bool(port) and self._opens(name) for name, port in zip(OPERATORS, ports, strict=True)]
        inport, outport = (port if done else "" for port, done in zip(ports, opened, strict=True))
        self._show((inport, outport))
        return all(done for port, done in zip(ports, opened, strict=True) if port), opened[1]

    def _opens(self, name: str) -> bool:
        operator = self._comp.opex(name)
        operator.cook(force=True)
        return not operator.warnings()

    def _show(self, ports: Pair) -> None:
        setIfChanged(self._comp.par.Inportused, "val", ports[0])
        setIfChanged(self._comp.par.Outportused, "val", ports[1])

    def _fill(self, ports: Pair) -> None:
        table = self._comp.opex("table_device").asType(td.tableDAT)
        fill(table, [list(DEVICE_HEADER), ["1", *ports, "", "1"]])
