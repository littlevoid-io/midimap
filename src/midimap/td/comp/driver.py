"""The driver of the `midimap` COMP: the one `Driver` names, or a generic driver set up by the table on `in_driver`."""
from __future__ import annotations

import midimap.td.base.td as td
from midimap.devices.catalog import DRIVERS
from midimap.drivers import driver
from midimap.drivers.settings import ABSOLUTE, Settings, parseSettings
from midimap.td.comp.tables import cells


class Driver:
    def __init__(self, ownerComp: COMP):
        self._comp = ownerComp
        # The driver of the settings of `in_driver`; None: the driver of `Driver`.
        self._configured: driver.Driver | None = None

    def settings(self) -> Settings | None:
        """The driver settings of `in_driver`; None while it is empty. Raises ValueError on an invalid table."""
        table = self._comp.opex("in_driver").asType(td.DAT)
        return parseSettings(cells(table)) if table.numRows else None

    def configure(self, settings: Settings | None) -> bool:
        """Takes the driver `settings` (None: the driver of `Driver`). True when they changed."""
        changed = settings != (None if self._configured is None else self._configured.settings)
        self._configured = None if settings is None else driver.Driver(settings)
        return changed

    def relative(self) -> bool:
        """Encoders send ticks: the encoder mode of the driver settings, else `Relativeencoders` on a driver that
        supports it."""
        if self._configured is not None:
            return self._configured.settings.encoder != ABSOLUTE
        return self.current().SUPPORT.relative and bool(self._comp.par.Relativeencoders.eval())

    def current(self) -> driver.Driver:
        """The driver in use: of `Driver`, or `Driver` of `drivers/driver.py` on the table of `in_driver`."""
        return DRIVERS[self._comp.par.Driver.eval()] if self._configured is None else self._configured
