"""The driver of the `midimap` COMP: the device `Driverused` names (`Driver`, or the one `auto` found), from the catalog
of the built-in devices and those of `Devicefolder`; or a generic driver set up by the table on `in_driver`."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import midimap.td.base.td as td
from midimap.devices.catalog import AUTOMATIC, BUILTIN, GENERIC, Catalog, merged
from midimap.drivers import driver
from midimap.drivers.settings import ABSOLUTE, Settings, parseSettings
from midimap.drivers.support import Support
from midimap.td.base.params import setIfChanged
from midimap.td.comp.tables import cells

AUTOMATIC_LABEL = "Automatic"


def menuItems(catalog: Catalog) -> dict[str, Any]:
    """The items of the menu `Driver`: `AUTOMATIC`, then the drivers of `catalog`."""
    return {"menuNames": [AUTOMATIC, *catalog.drivers],
            "menuLabels": [AUTOMATIC_LABEL, *(entry.SUPPORT.label for entry in catalog.drivers.values())]}


def setMenu(par: Par, catalog: Catalog) -> None:
    """The menu `Driver` from `catalog`, its item kept: TouchDesigner keeps the index of an item when the items
    change, so a new item before it would change the device."""
    item = par.eval()
    for key, value in menuItems(catalog).items():
        setIfChanged(par, key, value)
    setIfChanged(par, "val", item)


class Driver:
    def __init__(self, ownerComp: COMP):
        self._comp = ownerComp
        # The driver of the settings of `in_driver`; None: the driver of `Driverused`.
        self._configured: driver.Driver | None = None
        # The devices of the menu (`refresh`), dependable: the defaults of `Profile` and `Ledmin<kind>` follow it.
        self._catalog = td.tdu.Dependency(BUILTIN)
        # The driver of `Driverused` at the last `resolve`, dependable as the catalog.
        self._used = td.tdu.Dependency(BUILTIN.drivers[GENERIC])

    def catalog(self) -> Catalog:
        return self._catalog.val

    def refresh(self) -> Catalog:
        """Reads the device folders again, the built-in ones and those of `Devicefolder` (from the project folder
        when relative); the menu `Driver` follows."""
        found = merged(Path(td.project.folder, self._comp.par.Devicefolder.eval()))
        self._catalog.val = found
        setMenu(self._comp.par.Driver, found)
        return found

    def resolve(self) -> tuple[bool, list[str]]:
        """Writes `Driverused`: the device of `Driver`, `auto` by the ports TouchDesigner sees (`Catalog.choose`).
        Returns whether the driver changed, and the other devices `auto` found. Raises ValueError on an item not in
        the menu."""
        catalog, used = self.catalog(), self._comp.par.Driverused
        name, others = catalog.choose(self._comp.par.Driver.eval(), list(td.sysinfo.MIDIInputs),
                                      list(td.sysinfo.MIDIOutputs))
        changed = used.eval() != name or self._used.val is not catalog.drivers[name]
        if self._used.val is not catalog.drivers[name]:
            self._used.val = catalog.drivers[name]
        setIfChanged(used, "val", name)
        return changed, others

    def missing(self) -> bool:
        """`auto` found no device: `Driver` is `AUTOMATIC`, `Driverused` is `GENERIC` and `in_driver` is empty."""
        pars = self._comp.par
        return self._configured is None and pars.Driver.eval() == AUTOMATIC and pars.Driverused.eval() == GENERIC

    def profile(self) -> str:
        """The profile file of the device in use: the default of `Profile`."""
        return self.catalog().profile(self._comp.par.Driverused.eval()).as_posix()

    def settings(self) -> Settings | None:
        """The driver settings of `in_driver`; None while it is empty. Raises ValueError on an invalid table."""
        table = self._comp.opex("in_driver").asType(td.DAT)
        return parseSettings(cells(table)) if table.numRows else None

    def configure(self, settings: Settings | None) -> bool:
        """Takes the driver `settings` (None: the driver of `Driverused`). True when they changed."""
        changed = settings != (None if self._configured is None else self._configured.settings)
        self._configured = None if settings is None else driver.Driver(settings)
        return changed

    def relative(self) -> bool:
        """Encoders send ticks: the encoder mode of the driver settings, else `Relativeencoders` on a driver that
        supports it."""
        if self._configured is not None:
            return self._configured.settings.encoder != ABSOLUTE
        return self.current().SUPPORT.relative and bool(self._comp.par.Relativeencoders.eval())

    def support(self) -> Support:
        """What the driver in use supports: the enable expressions and the `Ledmin<kind>` defaults read it."""
        return self.current().SUPPORT

    def current(self) -> driver.Driver:
        """The driver in use: of `Driverused`, or `Driver` of `drivers/driver.py` on the table of `in_driver`."""
        return self._used.val if self._configured is None else self._configured
