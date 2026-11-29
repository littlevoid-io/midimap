"""Starts again after a failed start (`core/retry.py`, `core/connection.py`) on the XL3 in memory: the delays, their
reset, the retry pending dropped, `Autoreconnect` and `Active`, the status kept, and what a retry sends."""
from __future__ import annotations

from collections.abc import Callable

from midimap.core.connection import NO_ANSWER, NOT_CONNECTED, SETTLE
from midimap.core.fields import changed
from midimap.core.memory import MemoryDevice, MemoryStore
from midimap.core.retry import FIRST, LAST
from midimap.devices.catalog import DRIVERS

from .rig import Rig
from .test_candidates import DAW, INPUTS, OUTPUTS

DAW_ON = (0x9F, 12, 127)
FRAME = 1 / 60
AUTOMATIC = ("", "")


class Watched(MemoryDevice):
    """The XL3 in memory that notes the time of each scan and each status that differs from the one before."""

    def __init__(self, choice: tuple[str, str] = AUTOMATIC):
        super().__init__(DRIVERS["lcxl3"], choice=choice)
        self.scans: list[float] = []
        self.shown: list[str] = []

    def scan(self, then: Callable[[list[str], list[str]], None]) -> None:
        self.scans.append(self.time)
        super().scan(then)

    def show(self, status: str) -> None:
        if status != self.status:
            self.shown.append(status)
        super().show(status)


def started(device: Watched, listed: bool = False, reconnect: bool = True) -> Rig:
    """A host on `device`, which sees the XL3 ports when `listed`, started at time 0."""
    device.inputs, device.outputs = (INPUTS, OUTPUTS) if listed else ([], [])
    rig = Rig(MemoryStore(Active=True, Autoreconnect=reconnect), device)
    rig.start()
    return rig


def run(device: Watched, until: float) -> None:
    """Moves the clock to `until` in steps of a quarter second."""
    while device.time < until:
        device.advance(0.25)


def test_a_device_not_found_is_looked_for_again_after_delays_that_double_up_to_the_last() -> None:
    device = Watched()
    rig = started(device)
    binds = len(rig.surface.binds)
    run(device, 100)
    assert (FIRST, LAST) == (1.0, 30.0)
    assert device.scans == [0, 1, 3, 7, 15, 31, 61, 91]
    assert (device.shown, device.sent, len(rig.surface.binds)) == ([NOT_CONNECTED], [], binds)


def test_a_device_listed_later_gets_the_start_of_a_first_start_and_keeps_the_status_until_it_answers() -> None:
    device, fresh = Watched(), Watched()
    rig = started(device)
    started(fresh, listed=True)
    device.inputs, device.outputs = INPUTS, OUTPUTS
    run(device, 1)
    assert (device.tried, device.sent, device.status) == ([DAW], fresh.sent, NOT_CONNECTED)
    device.advance(FRAME)
    rig.host.receive(DAW_ON, device.now())
    run(device, 100)
    assert (device.scans, device.shown) == ([0, 1], [NOT_CONNECTED, "ready"])


def test_no_answer_is_tried_again_and_its_status_stays_between_the_tries() -> None:
    device = Watched()
    started(device, listed=True)
    run(device, 20)
    assert device.scans == [0, 5, 11, 19]
    assert device.shown == ["waiting for the device", NO_ANSWER]


def test_ports_set_by_hand_that_do_not_open_are_opened_again() -> None:
    device = Watched(("in", "out"))
    device.connected = False
    rig = started(device)
    run(device, 3)
    device.connected = True
    run(device, 7)
    assert (device.tried, device.status) == ([("in", "out")] * 4, NOT_CONNECTED)
    device.advance(FRAME)
    rig.host.receive(DAW_ON, device.now())
    assert device.shown == [NOT_CONNECTED, "ready"]


def test_a_device_change_starts_the_delays_again_and_drops_the_retry_pending() -> None:
    device = Watched()
    rig = started(device)
    run(device, 4)
    rig.host.reconnect()
    run(device, SETTLE)
    assert device.status == "reconnecting"
    run(device, 12)
    assert device.scans == [0, 1, 3, 4.5, 5.5, 7.5, 11.5]


def test_a_restart_starts_the_delays_again_and_drops_the_retry_pending() -> None:
    device = Watched()
    rig = started(device)
    run(device, 3.5)
    rig.host.start()
    run(device, 12)
    assert device.scans == [0, 1, 3, 3.5, 4.5, 6.5, 10.5]


def test_reconnect_off_stops_the_retries_and_on_starts_them_from_the_first_delay() -> None:
    device = Watched()
    rig = started(device)
    run(device, 4)
    rig.store.flags["Autoreconnect"] = False
    changed(rig.host, "Autoreconnect")
    run(device, 20)
    assert device.scans == [0, 1, 3]
    rig.store.flags["Autoreconnect"] = True
    changed(rig.host, "Autoreconnect")
    run(device, 24)
    assert device.scans == [0, 1, 3, 21, 23]


def test_without_reconnect_a_failed_start_stays() -> None:
    device = Watched()
    started(device, reconnect=False)
    run(device, 60)
    assert (device.scans, device.status) == ([0], NOT_CONNECTED)


def test_a_device_off_is_not_looked_for() -> None:
    device = Watched()
    rig = started(device)
    run(device, 4)
    rig.store.flags["Active"] = False
    rig.host.start()
    run(device, 60)
    assert (device.scans, device.status) == ([0, 1, 3, 4], "off")
