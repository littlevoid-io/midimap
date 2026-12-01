from __future__ import annotations

from functools import partial
from typing import TYPE_CHECKING

import midimap.td.base.td as td
from midimap.core.profile import bindable, parseProfile
from midimap.td.base.extension import getExtension
from midimap.td.base.params import setIfChanged
from midimap.td.comp.binder import Binder
from midimap.td.comp.controls import buildControls
from midimap.td.comp.devpars import exportPath, stampVersion
from midimap.td.comp.files import collapse
from midimap.td.comp.panelpars import ensureKey
from midimap.td.comp.pars import buildPages, outdated
from midimap.td.comp.tables import cells
from midimap.td.export.build import export
from midimap.version import VERSION

if TYPE_CHECKING:
    from collections.abc import Callable

# The table of `datexec_tables` that an edit writes and binds at once.
MAP_TABLE = "table_map"


class MidimapExt(Binder):
    """MIDI controller mapped to parameters (`docs/dev/touchdesigner-host.md`). `Reload` reads the device folders,
    `Load` the driver in use, the profile, driver and map tables, and starts the device or binds (`Host.connect`);
    `Reconnect` and `Relight` run the device; `Export` writes `midimap.tox`. The host, its parts, `Bind`, `Drive`,
    `Receive`, `Poll`, `Flush`, `DeviceName`, `ProfileFile` and `Support`: `comp/binder.py`."""

    def __init__(self, ownerComp: COMP):
        super().__init__(ownerComp, self._seek)

    def onInitTD(self) -> None:
        if outdated(self.ownerComp):
            buildPages(self._params)
        self._version()
        collapse(self.ownerComp.par.Mapfile)
        ensureKey(self.ownerComp.par.Panelkey)
        # A frame later: while the COMP loads, its tables are not cooked yet and a forced cook leaves them empty, so
        # `Load` would read an empty profile; no table change follows to load it again.
        td.run("args[0].Start()", self, delayFrames=1, delayRef=self.ownerComp)

    def Start(self) -> None:
        """`Reload` and `StartPresets`, a frame after `onInitTD`. An extension a reinit replaced does nothing."""
        if getExtension(self.ownerComp, MidimapExt) is not self:
            return
        self.Reload()
        self.StartPresets()

    def _version(self) -> None:
        """`Version` follows the running code; a COMP saved with another version: `Versionnote` and a warning."""
        before = stampVersion(self._params)
        if before not in ("", VERSION):
            self._logger.warning("midimap %s runs in a COMP saved with %s", VERSION, before)

    def onDestroyTD(self) -> None:
        self.Host.connection.sharing.end()

    def Build(self) -> None:
        self.ownerComp.currentPage = buildPages(self._params)
        self.Reload()

    def Reload(self) -> None:
        """At start, `Build`, `Reload` and a change of `Devicefolder`: the device folders are read again
        (`Driver.refresh`), the project folders left out shown after the status and logged, then `Load` restarts."""
        folder = self.ownerComp.par.Devicefolder
        collapse(folder)
        catalog = self._device.driver.refresh()
        for name in catalog.replaced:
            self._logger.info("The device %s of %s replaces the built-in one", name, folder.eval())
        errors = [f"{folder.eval()}/{name}: {error}" for name, error in catalog.errors.items()]
        for error in errors:
            self._logger.warning("Device left out: %s", error)
        self.Host.connection.remark("; ".join(errors))
        self.Load(restart=True)

    def Load(self, restart: bool = False) -> None:
        """Takes the driver in use (`Driverused`) and reads the tables (an invalid one: `Status`, no change); starts the
        device if needed, else binds the page. The profile (`switch_profile`) becomes current: its controls get their
        pars and a new session. `midiin` listens while `Active` is on."""
        # Set here, not by expression: TouchDesigner evaluates `active` of a MIDI In DAT while the COMP loads, before
        # it has a parent, and the error lands on another COMP (`/local`).
        setIfChanged(self.ownerComp.opex("midiin").par.active, "val", self.ownerComp.par.Active.eval())
        device = self._device
        try:
            changed = self._resolve()
            profile = parseProfile(cells(self.ownerComp.opex("switch_profile").asType(td.DAT)))
            settings = device.driver.settings()
            controls = bindable(profile)
            self.Host.load(profile, controls)
        except ValueError as error:
            self.Host.connection.note(str(error))
            return
        buildControls(self._params, controls)
        self.Host.connect(device.configure(settings) or restart or changed)

    def _resolve(self) -> bool:
        """`Driverused` from `Driver` (`Driver.resolve`); a new choice of `auto` logs the other devices found. True
        when the driver changed."""
        changed, others = self._device.driver.resolve()
        if changed and others:
            self._logger.info("Driver auto uses %s; also found: %s", self.ownerComp.par.Driverused.eval(),
                              ", ".join(others))
        return changed

    def Changed(self, table: str) -> None:
        """A table of `datexec_tables` changed: `Load`. Not for `table_map` holding the rows of the map: an edit binds
        them at once."""
        if table != MAP_TABLE or not self.Map.unchanged():
            self.Load()

    def Reconnect(self) -> None:
        """A device was connected or disconnected (`execute_devices`): once the changes settled the device starts
        again, keeping the map (`Connection.reconnect`); another driver in use (`auto`) loads its profile first."""
        self.Host.connection.reconnect(partial(self._reopen, self.Host.start))

    def _seek(self) -> None:
        """`auto` found no device (`Device.seek`): chosen again; still none: the next retry follows."""
        self._reopen(self.Host.connection.retry.failed)

    def _reopen(self, unchanged: Callable[[], None]) -> None:
        """`Driverused` again: another driver loads its profile and starts (`Load`); the same: `unchanged`."""
        try:
            changed = self._resolve()
        except ValueError as error:
            self.Host.connection.note(str(error))
            return
        if changed:
            self.Load(restart=True)
        else:
            unchanged()

    def StartPresets(self) -> None:
        """At start and when `Presetfolder` changes: the folder is stored relative to the project folder and listed,
        the files of the stored `Preset` read (`Presets.start`)."""
        collapse(self.ownerComp.par.Presetfolder)
        self.Presets.start()

    def Save(self) -> None:
        """The project is saved (`execute_save`): the files of the current preset, or of the live state, are written
        where they changed; the pages get the note (`Host.save`)."""
        self.Host.save()

    def Relight(self) -> None:
        """Sends every LED, display text and position again (an `Ledmin<kind>` par changed; `Host.relight`)."""
        self.Host.relight()

    def Export(self) -> None:
        """`Exporttox`: writes `midimap.tox` to `Exportpath` (`export/build.py`); logs the file or the failure."""
        try:
            path = export(self.ownerComp, exportPath(self.ownerComp))
        except (OSError, RuntimeError, ValueError) as error:
            self._logger.error("The export of midimap.tox failed: %s", error)
            return
        self._logger.info("midimap.tox written to %s", path)
