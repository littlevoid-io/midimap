"""The host of `MidimapExt` on the ports of this COMP (`core/host.py`), its promoted parts and the device input. Loading
and the device lifecycle: `midimap.py`."""
from __future__ import annotations

from typing import TYPE_CHECKING

from midimap.core.host import Host
from midimap.core.ports import Ports
from midimap.drivers.midi import Message
from midimap.td.base.extension import Extension
from midimap.td.comp.device import Device
from midimap.td.comp.files import FolderFiles, presetFolder
from midimap.td.comp.owners import NetworkOwners
from midimap.td.comp.store import ParStore
from midimap.td.comp.surface import CompSurface
from midimap.td.comp.targets import ParTargets
from midimap.td.comp.undo import UndoStack

if TYPE_CHECKING:
    from collections.abc import Callable

    from midimap.drivers.support import Support


class Binder(Extension):
    """`Host` runs `core` on the ports of this COMP (`docs/dev/architecture.md#host-ports`): `ParStore`, `ParTargets`,
    `NetworkOwners`, `FolderFiles`, `UndoStack`, `Device` and `CompSurface`. Its parts are promoted as `Map`, `Edits`,
    `Groups`, `Pages`, `Pins`, `Presets`, `Undo` and `Clipboard`. `Bind`, `Drive`, `Poll` and `Flush` run the host;
    `Receive` takes the device messages; `DeviceName`, `ProfileFile` and `Support` serve the panel and par expressions.
    `seek`: the device chosen again (`Device.seek`)."""

    def __init__(self, ownerComp: COMP, seek: Callable[[], None]):
        super().__init__(ownerComp)
        self._device = Device(ownerComp, seek)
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
        """One device message (`midiin`), received now (`Host.receive`)."""
        self.Host.receive(message, self._device.now())

    def Drive(self, control: str, value: float) -> list[str]:
        """A control input from the page (`Host.drive`); returns the targets skipped."""
        return self.Host.drive(control, value)

    def Poll(self) -> None:
        """A tick of `lfo_poll` (`Host.poll`)."""
        self.Host.poll()

    def Flush(self) -> None:
        """Sends what changed since the last flush (`Host.flush`): `table_state` and the device."""
        self.Host.flush()

    def DeviceName(self) -> str:
        """The name of the device, for the panel."""
        return self._device.driver.current().NAME

    def ProfileFile(self) -> str:
        """The default of `Profile`: the profile of the device in use."""
        return self._device.driver.profile()

    def Support(self) -> Support:
        """What the driver in use supports: the enable expressions and `Ledmin<kind>` defaults."""
        return self._device.driver.support()
