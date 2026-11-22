"""MIDI ports of the `surface` COMP: `table_device`, which `midiin` and `midiout` read, whether they opened the ports, and
the device changes that close them."""
from __future__ import annotations

import littlelib.td as td
from littlelib.midi.surface.comp.targets import fill

DEVICE_HEADER = ("id", "indevice", "outdevice", "definition", "channel")


class Ports:
    def __init__(self, ownerComp: COMP):
        self._comp = ownerComp
        # Device changes so far: a reopen that was planned before the last one is dropped.
        self.changes = 0

    def write(self) -> bool:
        """Writes `Inport` and `Outport` to `table_device`. True when they changed."""
        return self._fill(self._comp.par.Inport.eval(), self._comp.par.Outport.eval())

    def close(self) -> int:
        """Empties the ports of `table_device` for a device change; returns its number."""
        self._fill("", "")
        self.changes += 1
        return self.changes

    def opened(self) -> tuple[bool, bool]:
        """Whether the MIDI operators opened every port that is set, and the out port. A port they cannot open leaves
        a warning on its operator."""
        ports = {"midiin": self._comp.par.Inport.eval(), "midiout": self._comp.par.Outport.eval()}
        opened = {name: bool(port) and self._opens(name) for name, port in ports.items()}
        return all(opened[name] for name, port in ports.items() if port), opened["midiout"]

    def _opens(self, name: str) -> bool:
        operator = self._comp.opex(name)
        operator.cook(force=True)
        return not operator.warnings()

    def _fill(self, inport: str, outport: str) -> bool:
        table = self._comp.opex("table_device").asType(td.tableDAT)
        return fill(table, [list(DEVICE_HEADER), ["1", inport, outport, "", "1"]])
