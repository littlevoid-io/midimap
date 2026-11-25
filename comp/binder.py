"""The host of `MapperExt` on the ports of this COMP (`core/host.py`), its promoted parts and the device input. Loading
and the device lifecycle: `mapper.py`."""
from __future__ import annotations

from littlelib.midi.mapper.comp.device import Device
from littlelib.midi.mapper.comp.files import FolderFiles, presetFolder
from littlelib.midi.mapper.comp.owners import NetworkOwners
from littlelib.midi.mapper.comp.store import ParStore
from littlelib.midi.mapper.comp.surface import CompSurface
from littlelib.midi.mapper.comp.targets import ParTargets
from littlelib.midi.mapper.comp.undo import UndoStack
from littlelib.midi.mapper.core.events import Result
from littlelib.midi.mapper.core.host import Host
from littlelib.midi.mapper.core.ports import Ports
from littlelib.midi.mapper.drivers.generic import Message, Report
from littlelib.utils.extensions.little_ext import LittleExt


class Binder(LittleExt):
    """`Host` runs the mapper on the ports of this COMP (`docs/ports.md`): `ParStore`, `ParTargets`, `NetworkOwners`,
    `FolderFiles`, `UndoStack`, `Device` and `CompSurface`. Its parts are promoted as `Map`, `Edits`, `Groups`,
    `Pages`, `Pins`, `Presets`, `Undo` and `Clipboard`. `Bind`, `Drive`, `Apply`, `Poll` and `Flush` run the host;
    `Receive` takes the device messages."""

    def __init__(self, ownerComp: COMP):
        super().__init__(ownerComp)
        self._device = Device(ownerComp)
        targets = ParTargets(ownerComp)
        self.Host = Host(Ports(ParStore(ownerComp), targets, NetworkOwners(ownerComp, targets),
                               FolderFiles(lambda: presetFolder(ownerComp)), UndoStack(ownerComp, self), self._device,
                               CompSurface(ownerComp, lambda: self.Host)))
        host = self.Host
        self.Map, self.Edits, self.Groups, self.Pages = host.map, host.edits, host.groups, host.pages
        self.Pins, self.Presets, self.Undo, self.Clipboard = host.pins, host.presets, host.undo, host.clipboard

    def Bind(self) -> None:
        """Makes the page of `Page` live on the layer shown (`Host.bind`): session bindings, `table_bindings`, the
        control pars, then a flush."""
        self.Host.bind()

    def Receive(self, message: Message) -> None:
        """One device message (`midiin`): a report that changes readiness binds again; input applies while ready."""
        event = self.Host.decode(message)
        if isinstance(event, Report):
            if self._device.report(event):
                self.Host.forget()
                self.Bind()
            return
        if event is not None and self._device.ready:
            self.Host.input(event)

    def Drive(self, control: str, value: float) -> list[str]:
        """A control input from the page (`Host.drive`); returns the targets skipped."""
        return self.Host.drive(control, value)

    def Apply(self, results: list[Result]) -> list[str]:
        """The one write entry of values and actions (`Host.apply`); returns the targets skipped."""
        return self.Host.apply(results)

    def Poll(self) -> None:
        """A tick of `lfo_poll` (`Host.poll`)."""
        self.Host.poll()

    def Flush(self) -> None:
        """Sends what changed since the last flush (`Host.flush`): `table_state` and the device."""
        self.Host.flush()
