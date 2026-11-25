from __future__ import annotations

import littlelib.td as td
from littlelib.midi.mapper.comp.binder import Binder
from littlelib.midi.mapper.comp.controls import buildControls
from littlelib.midi.mapper.comp.files import collapse
from littlelib.midi.mapper.comp.pars import buildPages
from littlelib.midi.mapper.comp.tables import cells
from littlelib.midi.mapper.core.profile import bindable, parseProfile
from littlelib.utils.params.params import setIfChanged

# The table of `datexec_tables` that an edit writes and binds at once.
MAP_TABLE = "table_map"


class MapperExt(Binder):
    """MIDI controller mapped to parameters (`docs/code.md`). `Load` reads the profile, driver and map tables and
    binds; `Start`, `Reconnect` and `Relight` run the device. The host, its parts, `Bind`, `Apply`, `Drive`,
    `Receive`, `Poll` and `Flush`: `comp/binder.py`."""

    def onInitTD(self) -> None:
        collapse(self.ownerComp.par.Mapfile)
        self.Load()
        self.StartPresets()

    def Build(self) -> None:
        self.ownerComp.currentPage = buildPages(self._params)
        self.Load()

    def Load(self, restart: bool = False) -> None:
        """Reads the tables (an invalid one: `Status`, no change); starts the device if needed, else binds the page.
        The profile (`switch_profile`) becomes current: its controls get their pars and a new session."""
        device = self._device
        try:
            profile = parseProfile(cells(self.ownerComp.opex("switch_profile").asType(td.DAT)))
            settings = device.driver.settings()
            controls = bindable(profile)
            self.Map.load(controls)
        except ValueError as error:
            setIfChanged(self.ownerComp.par.Status, "val", str(error))
            return
        buildControls(self._params, controls)
        self.Host.take(profile, controls)
        if device.prepare(settings) or restart or not device.ready:
            # One frame later: the MIDI ports follow `table_device` when they cook.
            run("args[0].Start()", self, delayFrames=1)
            return
        self.Host.forget()
        self.Bind()

    def Changed(self, table: str) -> None:
        """A table of `datexec_tables` changed: `Load`. Not for `table_map` holding the rows of the map: an edit binds
        them at once."""
        if table != MAP_TABLE or not self.Map.unchanged():
            self.Load()

    def DeviceName(self) -> str:
        """The name of the device, for the panel."""
        return self._device.driver.current().NAME

    def Start(self) -> None:
        """Starts or releases the device (`Active`) and binds the page; the device is sent every state again."""
        self.Host.forget()
        self._device.start(self.Host.controls)
        self.Bind()

    def Reconnect(self) -> None:
        """A device was connected or disconnected (`execute_devices`): the device starts again, keeping the map."""
        self._device.reconnect(self.Load)

    def StartPresets(self) -> None:
        """At start and when `Presetfolder` changes: the folder is stored relative to the project folder and listed,
        the files of the stored `Preset` read (`Presets.start`)."""
        collapse(self.ownerComp.par.Presetfolder)
        self.Presets.start()

    def Save(self) -> None:
        """The project is saved (`execute_save`): the files of the current preset, or of the live state, are written
        where they changed."""
        self.Presets.saveProject()

    def Relight(self) -> None:
        """Sends every LED, display text and position again (an `Ledmin<kind>` par changed)."""
        self.Host.forget()
        self.Flush()
