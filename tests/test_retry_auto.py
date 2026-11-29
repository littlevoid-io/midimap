"""Starts again while the automatic choice found no device (`Device.missing`, `core/connection.py`): the host chooses
again at each retry (`Device.seek`), after delays that double; a device found loads its profile and starts. Ports set by
hand are no missing device. The hosts' side: `test_support.py` (TouchDesigner), `test_browser_auto.py`."""
from __future__ import annotations

from midimap.core.connection import NOT_CONNECTED
from midimap.core.fields import changed
from midimap.core.memory import MemoryStore
from midimap.core.profile import bindable
from midimap.devices.catalog import DRIVERS

from .helpers import lcxl3
from .rig import Rig
from .test_candidates import DAW, INPUTS, OUTPUTS
from .test_retry import AUTOMATIC, DAW_ON, FRAME, Watched, run


class Absent(Watched):
    """The generic driver in place of the XL3 that `auto` did not find; a seek finds the XL3 once its ports are listed:
    its profile loads and it starts, as `MidimapExt.Load` with a restart; else the next retry follows."""

    def __init__(self, choice: tuple[str, str] = AUTOMATIC):
        super().__init__(choice)
        self.driver, self.absent = DRIVERS["generic"], True
        self.rig: Rig | None = None

    def seek(self) -> None:
        super().seek()
        assert self.rig is not None
        host = self.rig.host
        if not self.inputs:
            host.connection.retry.failed()
            return
        self.driver, self.absent = DRIVERS["lcxl3"], False
        host.load(lcxl3(), bindable(lcxl3()))
        host.connect(True)


def started(device: Absent, reconnect: bool = True) -> Rig:
    """A host on `device`, seeing no ports, started at time 0 on the generic profile (none)."""
    rig = Rig(MemoryStore(Active=True, Autoreconnect=reconnect), device)
    device.rig = rig
    rig.start([])
    return rig


def test_no_device_found_shows_not_connected_and_is_sought_after_delays_that_double() -> None:
    device = Absent()
    rig = started(device)
    run(device, 100)
    assert device.seeks == [1, 3, 7, 15, 31, 61, 91]
    assert (device.shown, device.scans, device.tried) == ([NOT_CONNECTED], [], [AUTOMATIC])
    assert (rig.host.connection.ready, len(rig.surface.binds)) == (False, 1)


def test_a_device_listed_later_is_taken_at_the_next_seek_its_profile_loads_and_it_starts() -> None:
    device = Absent()
    rig = started(device)
    run(device, 2)
    device.inputs, device.outputs = INPUTS, OUTPUTS
    run(device, 3)
    assert (device.seeks, device.scans, device.tried) == ([1, 3], [3], [AUTOMATIC, DAW])
    assert [control.name for control in rig.host.controls] == [control.name for control in lcxl3()]
    device.advance(FRAME)
    rig.host.receive(DAW_ON, device.now())
    run(device, 100)
    assert (device.seeks, device.shown) == ([1, 3], [NOT_CONNECTED, "waiting for the device", "ready"])


def test_reconnect_off_stops_the_seeks_and_on_starts_them_from_the_first_delay() -> None:
    device = Absent()
    rig = started(device)
    run(device, 4)
    rig.store.flags["Autoreconnect"] = False
    changed(rig.host, "Autoreconnect")
    run(device, 20)
    assert device.seeks == [1, 3]
    rig.store.flags["Autoreconnect"] = True
    changed(rig.host, "Autoreconnect")
    run(device, 24)
    assert device.seeks == [1, 3, 21, 23]


def test_without_reconnect_no_device_found_is_not_sought() -> None:
    device = Absent()
    started(device, reconnect=False)
    run(device, 60)
    assert (device.seeks, device.status) == ([], NOT_CONNECTED)


def test_the_generic_driver_on_ports_set_by_hand_is_ready_and_never_sought() -> None:
    device = Absent(("in", "out"))
    started(device)
    run(device, 60)
    assert (device.seeks, device.shown) == ([], ["ready"])


def test_a_device_change_while_none_is_found_starts_the_delays_again() -> None:
    device = Absent()
    rig = started(device)
    run(device, 4)
    rig.host.reconnect()
    run(device, 12)
    assert device.seeks == [1, 3, 5.5, 7.5, 11.5]
