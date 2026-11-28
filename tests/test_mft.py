"""The Midi Fighter Twister (`devices/mft`: tables and `driver.py`) in the core host (`rig.py`), the device in memory on
its USB port name: the pair found by name, the bank select, ready at once (no `IDENTIFY`, no identity request); then
the RGB segment of each encoder in its binding colour and the ring at its position; a turn, a push, the stop."""
from __future__ import annotations

from midimap.core.memory import MemoryDevice, MemoryStore
from midimap.core.presets import textCells
from midimap.core.profile import parseProfile
from midimap.core.rows import Row, toCells
from midimap.devices.catalog import DEVICES, profile

from .rig import Rig

PORTS = ["Microsoft GS Wavetable Synth", "Midi Fighter Twister"]
# Bytes from `notes.md`: bank 1 on channel 4.
BANK_1 = (0xB3, 0x00, 0x7F)
# `k1` red at position 0.25: level 0.25 from `Ledminencoder` 0.5 is brightness 0.625, red 79 of 127.
# Colour `B1 00 54` (84: red on the Classic scale), brightness `B2 00 24` (17 + 19 of 30 steps), ring `B0 00 20` (32).
K1_RED, K1_BRIGHT, K1_RING = (0xB1, 0x00, 0x54), (0xB2, 0x00, 0x24), (0xB0, 0x00, 0x20)
# An unbound encoder: the active colour, brightness 0 (off).
UNBOUND = [message for index in range(1, 16) for message in ((0xB1, index, 0x7F), (0xB2, index, 0x11))]
# Encoder 1 turn and push (CC 0 on channels 1 and 2).
TURN, PUSH = (0xB0, 0x00), (0xB1, 0x00)


def started() -> Rig:
    """The Twister found by name: `k1` red on `noise1:Amp` at 0.25, `k1press` a toggle of `noise1:Flag`."""
    rows = [Row("k1", "noise1:Amp", color="ff0000"), Row("k1press", "noise1:Flag", mode="toggle")]
    device = MemoryDevice(DEVICES["mft"], choice=("", ""))
    device.inputs, device.outputs = PORTS, PORTS
    rig = Rig(MemoryStore(toCells(rows), Active=True), device)
    rig.registry.add("noise1", {"Amp": 0.25, "Flag": 0.0})
    rig.start(parseProfile(textCells(profile("mft").read_text(encoding="utf-8"))))
    rig.host.flush()
    return rig


def value(rig: Rig, name: str) -> float:
    return rig.registry.owners[0].pars[name].value


def test_the_port_opens_by_name_gets_bank_1_and_is_ready_at_once() -> None:
    device = started().device
    assert (device.ports, device.sent[:1], device.status) == (
        ("Midi Fighter Twister", "Midi Fighter Twister"), [BANK_1], "ready")


def test_each_encoder_gets_its_colour_and_brightness_then_the_bound_ring_its_position() -> None:
    assert started().device.sent[1:] == [K1_RED, K1_BRIGHT, *UNBOUND, K1_RING]


def test_a_turn_sets_the_value_and_the_brightness_follows_it() -> None:
    rig = started()
    sent = len(rig.device.sent)
    rig.host.receive((*TURN, 127), rig.device.now())
    rig.host.flush()
    assert (value(rig, "Amp"), rig.device.sent[sent:]) == (1.0, [(0xB1, 0x00, 0x54), (0xB2, 0x00, 0x2F)])


def test_a_push_flips_its_toggle_and_sends_nothing_back() -> None:
    rig = started()
    sent = len(rig.device.sent)
    rig.host.receive((*PUSH, 127), rig.device.now())
    rig.host.receive((*PUSH, 0), rig.device.now())
    rig.host.flush()
    assert (value(rig, "Flag"), rig.device.sent[sent:]) == (1.0, [])


def test_the_stop_returns_every_segment_to_its_own_colour_and_brightness() -> None:
    expected = [message for index in range(16) for message in ((0xB1, index, 0x00), (0xB2, index, 0x00))]
    assert DEVICES["mft"].stop() == expected
