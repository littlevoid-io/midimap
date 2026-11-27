"""The generic driver in the core host (`rig.py`) on the device in memory, set up by a driver table: the ports set by
hand, the start and stop messages, readiness with and without an answer, relative ticks and value feedback. The driver
on its own: `test_generic.py`; the empty ports it finds: `test_detection.py`."""
from __future__ import annotations

import pytest  # type: ignore[import-not-found]

from midimap.core.detection import TRY
from midimap.core.memory import MemoryDevice, MemoryStore
from midimap.core.rows import Row, toCells
from midimap.drivers.generic import Generic
from midimap.drivers.identity import REQUEST
from midimap.drivers.settings import parseSettings

from .rig import Rig

PORTS = ("Twister In", "Twister Out")
START, STOP, READY = (0xB0, 0x7F, 1), (0xB0, 0x7F, 0), (0xF0, 0x7E, 0x00, 0x06, 0x02, 0x00, 0xF7)
# `k1` of the XL3 profile: channel 16, controller 13, number 13.
K1 = (0xBF, 13)
FRAME = 1 / 60


def rig(*lines: list[str], active: bool = True) -> Rig:
    """A map with `k1` on `noise1:Amp` (0.25) and the generic driver of the driver table `lines` on `PORTS`."""
    settings = parseSettings([["setting", "value"], ["start", "B0 7F 01"], ["stop", "B0 7F 00"], *lines])
    rig = Rig(MemoryStore(toCells([Row("k1", "noise1:Amp")]), Active=active),
              MemoryDevice(Generic(settings), choice=PORTS))
    rig.registry.add("noise1", {"Amp": 0.25})
    rig.start()
    return rig


def amp(rig: Rig) -> float:
    return rig.registry.owners[0].pars["Amp"].value


def test_without_an_answer_the_ports_set_by_hand_open_and_the_device_is_ready_at_once() -> None:
    started = rig()
    device = started.device
    assert (device.tried, device.sent[0], device.status, started.host.connection.ready) == ([PORTS], START, "ready",
                                                                                            True)
    assert REQUEST not in device.sent
    started.host.receive((*K1, 127), device.now())
    assert amp(started) == 1.0


def test_with_an_answer_input_waits_for_it_and_no_other_port_is_tried() -> None:
    started = rig(["ready", "F0 7E 00 06 02"])
    device = started.device
    assert (device.status, started.host.connection.ready) == ("waiting for the device", False)
    device.advance(FRAME)
    started.host.receive((*K1, 127), device.now())
    assert amp(started) == 0.25
    started.host.receive(READY, device.now())
    started.host.receive((*K1, 127), device.now())
    device.advance(5 * TRY)
    assert (device.status, amp(started), device.tried) == ("ready", 1.0, [PORTS])


def test_a_device_off_gets_the_stop_messages() -> None:
    device = rig(active=False).device
    assert (device.tried, device.sent, device.status) == ([PORTS], [STOP], "off")


def test_relative_ticks_in_twos_step_the_value_both_ways() -> None:
    started = rig(["encoder", "twos"])
    started.host.receive((*K1, 1), started.device.now())
    up = amp(started)
    started.host.receive((*K1, 127), started.device.now())
    assert (up > 0.25, amp(started)) == (True, pytest.approx(0.25))


def test_value_feedback_sends_the_position_of_each_bound_control_on_its_source() -> None:
    started = rig(["feedback", "value"])
    assert (*K1, 32) in started.device.sent
    started.device.sent = []
    started.host.receive((*K1, 127), started.device.now())
    started.host.flush()
    assert started.device.sent == [(*K1, 127)]
