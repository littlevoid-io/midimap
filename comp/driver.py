"""The driver of the `mapper` COMP: the one `Driver` names, or a generic driver set up by the table on `in_driver`."""
from __future__ import annotations

import littlelib.midi.mapper.base.td as td
from littlelib.midi.mapper.comp.tables import cells
from littlelib.midi.mapper.drivers.catalog import DRIVERS
from littlelib.midi.mapper.drivers.generic import Generic
from littlelib.midi.mapper.drivers.settings import ABSOLUTE, Settings, parseSettings


class Driver:
    def __init__(self, ownerComp: COMP):
        self._comp = ownerComp
        # The driver of the settings of `in_driver`; None: the driver of `Driver`.
        self._configured: Generic | None = None

    def settings(self) -> Settings | None:
        """The driver settings of `in_driver`; None while it is empty. Raises ValueError on an invalid table."""
        table = self._comp.opex("in_driver").asType(td.DAT)
        return parseSettings(cells(table)) if table.numRows else None

    def configure(self, settings: Settings | None) -> bool:
        """Takes the driver `settings` (None: the driver of `Driver`). True when they changed."""
        changed = settings != (None if self._configured is None else self._configured.settings)
        self._configured = None if settings is None else Generic(settings)
        return changed

    def relative(self) -> bool:
        """Encoders send ticks: the encoder mode of the driver settings, else `Relativeencoders` on a driver that
        supports it."""
        if self._configured is not None:
            return self._configured.settings.encoder != ABSOLUTE
        return self.current().SUPPORT.relative and bool(self._comp.par.Relativeencoders.eval())

    def current(self):
        """The driver module or `Generic` in use."""
        return DRIVERS[self._comp.par.Driver.eval()] if self._configured is None else self._configured
