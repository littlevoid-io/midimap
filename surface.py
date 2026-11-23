from __future__ import annotations

from littlelib.midi.surface.comp.binder import Binder
from littlelib.midi.surface.comp.pars import buildPages
from littlelib.midi.surface.core.profile import bindable
from littlelib.utils.params.params import setIfChanged

# The table of `datexec_tables` that an edit writes and binds at once.
MAP_TABLE = "table_map"


class SurfaceExt(Binder):
    """MIDI controller mapped to parameters (`docs/code.md`). `Load` reads the profile, driver and map tables and
    binds; `Start`, `Reconnect` and `Relight` run the device. The parts, `Bind`, `Apply`, `Drive`, `Receive`, `Poll`
    and `Flush`: `comp/binder.py`; the profile, the session and the device: `comp/hardware.py`."""

    def onInitTD(self) -> None:
        # One frame later: TouchDesigner builds the extension again when an operator appears at a path that `onInitTD`
        # looked up, as a target owner renamed back does; the new extension has lost the renames it followed.
        run("args[0].Initialize()", self, delayFrames=1)

    def Initialize(self) -> None:
        """Loads the map and lists the presets once the extension is built."""
        self.Map.collapse()
        self.Load()
        self.Presets.start()

    def Build(self) -> None:
        self.ownerComp.currentPage = buildPages(self._params)
        self.Load()

    def Load(self, restart: bool = False) -> None:
        """Reads the tables (an invalid one: `Status`, no change); starts the device if needed, else binds the page."""
        hardware, device = self._hardware, self._hardware.device
        try:
            profile, settings = hardware.read()
            controls = bindable(profile)
            self.Map.load(controls)
        except ValueError as error:
            setIfChanged(self.ownerComp.par.Status, "val", str(error))
            return
        hardware.take(profile, controls)
        if device.prepare(settings) or restart or not device.ready:
            # One frame later: the MIDI ports follow `table_device` when they cook.
            run("args[0].Start()", self, delayFrames=1)
            return
        device.forget()
        self.Bind()

    def Changed(self, table: str) -> None:
        """A table of `datexec_tables` changed: `Load`. Not for `table_map` holding the rows of the map: an edit binds
        them at once."""
        if table != MAP_TABLE or not self.Map.unchanged():
            self.Load()

    def DeviceName(self) -> str:
        """The name of the device, for the screen map."""
        return self._hardware.device.driver.current().NAME

    def Start(self) -> None:
        """Starts or releases the device (`Active`) and binds the page."""
        self._hardware.device.start(self._hardware.controls)
        self.Bind()

    def Reconnect(self) -> None:
        """A device was connected or disconnected (`execute_devices`): the device starts again, keeping the map."""
        self._hardware.device.reconnect(self.Load)

    def Save(self) -> None:
        """The project is saved (`execute_save`): the files of the current preset, or of the live state, are written
        where they changed."""
        self.Presets.saveProject()

    def Relight(self) -> None:
        """Sends every LED, display text and position again (an `Ledmin<kind>` par changed)."""
        self._hardware.device.forget()
        self.Flush()
