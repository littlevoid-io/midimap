"""Starts again while the device is not connected (`connection.py`): a failed start is followed by another after a
delay that doubles each time. Times as in `connection.py`."""
from __future__ import annotations

from collections.abc import Callable
from functools import partial
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from midimap.core.device import Device
    from midimap.core.storage import Store

# Seconds before the first start again after a failed start, and the most between two.
FIRST = 1.0
LAST = 30.0


class Retry:
    """`failed`: a start failed; while `Active` and `Autoreconnect` are on, `again` is called after the delay: `FIRST`
    seconds, then twice the one before, at most `LAST`. `reset`: the delays begin at `FIRST` again and the call
    pending does nothing. `running`: the start in progress is one of `again`."""

    def __init__(self, device: Device, store: Store, again: Callable[[], None]):
        self._device = device
        self._store = store
        self._again = again
        self.running = False
        self._delay = FIRST
        # Calls asked for and resets so far: a call asked for before the last does nothing.
        self._runs = 0

    def failed(self) -> None:
        if self._store.flag("Active") and self._store.flag("Autoreconnect"):
            self._runs += 1
            self._device.later(self._delay, partial(self._fire, self._runs))

    def reset(self) -> None:
        self._runs += 1
        self._delay = FIRST
        self.running = False

    def _fire(self, run: int) -> None:
        if run == self._runs:
            self._delay = min(self._delay * 2, LAST)
            self.running = True
            self._again()
