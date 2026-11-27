"""The MiniLab 3 tables (`devices/minilab3`) on the generic driver in the core host (`rig.py`), the device in memory on
the port names of the probe: the plain pair found without a unit number, the DAW connect and its answer, a knob, the
main encoder's relative ticks, a pad. Port pairs: `test_candidates.py`; the generic driver on any table:
`test_generic_device.py`."""
from __future__ import annotations

import pytest  # type: ignore[import-not-found]

from midimap.core.detection import TRY
from midimap.core.memory import MemoryDevice, MemoryStore
from midimap.core.presets import textCells
from midimap.core.profile import parseProfile
from midimap.core.rows import Row, toCells
from midimap.devices.catalog import DEVICES, profile

from .rig import Rig
from .test_candidates import MINILAB, MINILAB_INPUTS, MINILAB_OUTPUTS

HEADER = (0xF0, 0x00, 0x20, 0x6B, 0x7F, 0x42, 0x02)
DISCONNECT, CONNECT = (*HEADER, 0x02, 0x40, 0x6A, 0x20, 0xF7), (*HEADER, 0x02, 0x40, 0x6A, 0x21, 0xF7)
# The answer to the connect: the pad bank report, bank A.
BANK = (*HEADER, 0x00, 0x40, 0x63, 0x00, 0xF7)
# Knob 1 (CC 86), the main encoder turn (CC 28), pad 1 (note 36 on channel 10).
KNOB, MAIN, PAD, PAD_OFF = (0xB0, 86), (0xB0, 28), (0x99, 36), (0x89, 36)
FRAME = 1 / 60


def started(answer: bool = True) -> Rig:
    """The MiniLab on the ports of the probe, found by name: `k1` on `noise1:Amp`, `main` on `noise1:Seed`, `p1` a
    toggle of `noise1:Flag`; the device answers the start one frame later when `answer`."""
    rows = [Row("k1", "noise1:Amp"), Row("main", "noise1:Seed"), Row("p1", "noise1:Flag", mode="toggle")]
    device = MemoryDevice(DEVICES["minilab3"], choice=("", ""))
    device.inputs, device.outputs = MINILAB_INPUTS, MINILAB_OUTPUTS
    rig = Rig(MemoryStore(toCells(rows), Active=True), device)
    rig.registry.add("noise1", {"Amp": 0.25, "Seed": 0.5, "Flag": 0.0})
    rig.start(parseProfile(textCells(profile("minilab3").read_text(encoding="utf-8"))))
    if answer:
        device.advance(FRAME)
        rig.host.receive(BANK, device.now())
    return rig


def value(rig: Rig, name: str) -> float:
    return rig.registry.owners[0].pars[name].value


def receive(rig: Rig, *messages: tuple[int, ...]) -> None:
    for message in messages:
        rig.host.receive(message, rig.device.now())


def test_the_plain_pair_opens_by_name_gets_disconnect_then_connect_and_the_bank_report_makes_it_ready() -> None:
    waiting = started(answer=False)
    device = waiting.device
    assert (device.tried, device.sent, device.status) == ([MINILAB], [DISCONNECT, CONNECT], "waiting for the device")
    receive(waiting, (*KNOB, 127))
    assert value(waiting, "Amp") == 0.25
    device.advance(FRAME)
    receive(waiting, BANK)
    device.advance(5 * TRY)
    assert (device.tried, device.ports, device.status) == ([MINILAB], MINILAB, "ready")


def test_a_knob_sends_positions_and_nothing_goes_back_to_the_device() -> None:
    rig = started()
    receive(rig, (*KNOB, 127))
    rig.host.flush()
    assert (value(rig, "Amp"), rig.device.sent) == (1.0, [DISCONNECT, CONNECT])


def test_the_main_encoder_steps_by_offset_ticks_a_click_left_twice_as_far() -> None:
    rig = started()
    receive(rig, (*MAIN, 65))
    assert value(rig, "Seed") == pytest.approx(0.5 + 1 / 127)
    receive(rig, (*MAIN, 62))
    assert value(rig, "Seed") == pytest.approx(0.5 - 1 / 127)


def test_a_pad_press_flips_its_toggle_and_the_release_does_nothing() -> None:
    rig = started()
    receive(rig, (*PAD, 100), (*PAD_OFF, 0))
    assert value(rig, "Flag") == 1.0
    receive(rig, (*PAD, 40))
    assert value(rig, "Flag") == 0.0
