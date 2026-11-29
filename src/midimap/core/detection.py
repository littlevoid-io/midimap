"""The ports of a start (`connection.py`): those set by hand, or, while both are empty, the pairs that may be the device
(`candidates.py`), opened in turn until the device answers its start. Times as in `connection.py`."""
from __future__ import annotations

from collections.abc import Callable
from functools import partial
from typing import TYPE_CHECKING

from midimap.core.candidates import Pair, pairs

if TYPE_CHECKING:
    from midimap.core.device import Device
    from midimap.drivers.support import Naming

# Seconds a found pair has to answer the start before the next pair opens.
TRY = 1.0


class Detection:
    """`start` opens the ports of a start and calls `begin(connected)` once they are open: the ports set by hand
    (`Device.chosen`), else the best pair found (`automatic`). After a start sent on a found pair, `wait`: without
    `keep` within `TRY` seconds the next pair opens; after the last, `failed`. No pair found: the ports close and
    `begin(False)`. A driver without a handshake gets the best pair only, kept without an answer. A driver without
    `naming` finds nothing: its empty ports stay empty."""

    def __init__(self, device: Device, begin: Callable[[bool], None], failed: Callable[[], None]):
        self._device = device
        self._begin = begin
        self._failed = failed
        self.automatic = False
        # The pairs not tried yet and the number tried, of this start.
        self._pairs: list[Pair] = []
        self._tried = 0
        # Starts, stops and keeps so far: a scan, an open or a timeout of an earlier one does nothing.
        self._run = 0

    def start(self) -> None:
        self._run += 1
        self._tried = 0
        device = self._device
        chosen, driver = device.chosen(), device.current()
        naming = None if any(chosen) else driver.SUPPORT.naming
        self.automatic = naming is not None
        if naming is not None:
            device.scan(partial(self._scanned, self._run, naming))
        else:
            self._pairs = [chosen]
            self._next(self._run)

    def stop(self) -> None:
        """The ports close (a device change): what this start still waits for does nothing."""
        self._run += 1

    def keep(self) -> None:
        """The device answered: the pair open stays."""
        self._run += 1

    def wait(self) -> bool:
        """A start went to the ports open: a found pair gets `TRY` seconds to answer (`keep`). True when it waits: the
        next pair or `failed` follows."""
        waits = self.automatic and self._tried > 0 and self._device.current().HANDSHAKE
        if waits:
            self._device.later(TRY, partial(self._timeout, self._run))
        return waits

    def _scanned(self, run: int, naming: Naming, inputs: list[str], outputs: list[str]) -> None:
        if run == self._run:
            found = pairs(naming, inputs, outputs)
            self._pairs = found if self._device.current().HANDSHAKE else found[:1]
            self._next(run)

    def _next(self, run: int) -> None:
        """Opens the next pair; none left: the ports close, and either every pair was tried or none was found."""
        if not self._pairs:
            self._device.close()
            if self._tried:
                self._failed()
            else:
                self._begin(False)
            return
        self._tried += 1
        self._device.open(self._pairs.pop(0), partial(self._opened, run))

    def _opened(self, run: int, connected: bool) -> None:
        if run == self._run:
            self._begin(connected)

    def _timeout(self, run: int) -> None:
        if run == self._run:
            self._next(run)
