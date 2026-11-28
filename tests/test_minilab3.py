"""The MiniLab 3 (`devices/minilab3`: tables and `driver.py`) in the core host (`rig.py`), the device in memory on the
port names of the probe: the plain pair found without a unit number, the DAW connect and identity request, the bank
report making it ready, then pad colours and display text; a knob, the main encoder's relative ticks, a pad toggle
lighting its pad, the page note on line 2. Port pairs: `test_candidates.py`; the generic driver on any table:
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

# Bytes from `notes.md`.
HEADER = (0xF0, 0x00, 0x20, 0x6B, 0x7F, 0x42, 0x02)
DISCONNECT, CONNECT = (*HEADER, 0x02, 0x40, 0x6A, 0x20, 0xF7), (*HEADER, 0x02, 0x40, 0x6A, 0x21, 0xF7)
IDENTITY = (0xF0, 0x7E, 0x7F, 0x06, 0x01, 0xF7)
STARTED = [DISCONNECT, CONNECT, IDENTITY]
# The answer to the connect: the pad bank report, bank A.
BANK = (*HEADER, 0x00, 0x40, 0x63, 0x00, 0xF7)
# Pad RGB `... 02 02 16 <id> <R> <G> <B> F7`, pad 1 is id 34: dim at `Ledminbutton` 0.15, full, the others off.
PAD_1_DIM = (*HEADER, 0x02, 0x16, 0x34, 0x13, 0x13, 0x13, 0xF7)
PAD_1_FULL = (*HEADER, 0x02, 0x16, 0x34, 0x7F, 0x7F, 0x7F, 0xF7)
PADS_OFF = [(*HEADER, 0x02, 0x16, pad, 0x00, 0x00, 0x00, 0xF7) for pad in range(0x35, 0x3C)]
# Display, two lines: `Live`, `Page 1 / 1`.
TITLE = (0xF0, 0x00, 0x20, 0x6B, 0x7F, 0x42, 0x04, 0x02, 0x60, 0x1F, 0x02, 0x01, 0x00, 0x01, 0x4C, 0x69, 0x76, 0x65,
         0x00, 0x02, 0x50, 0x61, 0x67, 0x65, 0x20, 0x31, 0x20, 0x2F, 0x20, 0x31, 0x00, 0xF7)
# Knob value `... 21 10 40 <id> 00 <value> F7`, knob 1 is id 07: `Amp` at 0.25 of 0..1.
KNOB_1_SET = (0xF0, 0x00, 0x20, 0x6B, 0x7F, 0x42, 0x21, 0x10, 0x40, 0x07, 0x00, 0x20, 0xF7)
# Knob 1 (CC 86), the main encoder turn (CC 28), pad 1 (note 36 on channel 10).
KNOB, MAIN, PAD, PAD_OFF = (0xB0, 86), (0xB0, 28), (0x99, 36), (0x89, 36)
FRAME = 1 / 60


def started(answer: bool = True) -> Rig:
    """The MiniLab on the ports of the probe, found by name: `k1` on `noise1:Amp`, `main` on `noise1:Seed`, `p1` a
    toggle of `noise1:Flag`; the device answers the start one frame later when `answer`, then the host flushes."""
    rows = [Row("k1", "noise1:Amp"), Row("main", "noise1:Seed"), Row("p1", "noise1:Flag", mode="toggle")]
    device = MemoryDevice(DEVICES["minilab3"], choice=("", ""))
    device.inputs, device.outputs = MINILAB_INPUTS, MINILAB_OUTPUTS
    rig = Rig(MemoryStore(toCells(rows), Active=True), device)
    rig.registry.add("noise1", {"Amp": 0.25, "Seed": 0.5, "Flag": 0.0})
    rig.start(parseProfile(textCells(profile("minilab3").read_text(encoding="utf-8"))))
    if answer:
        device.advance(FRAME)
        rig.host.receive(BANK, device.now())
        rig.host.flush()
    return rig


def value(rig: Rig, name: str) -> float:
    return rig.registry.owners[0].pars[name].value


def receive(rig: Rig, *messages: tuple[int, ...]) -> None:
    for message in messages:
        rig.host.receive(message, rig.device.now())


def test_the_plain_pair_opens_by_name_gets_disconnect_connect_identity_and_the_bank_report_makes_it_ready() -> None:
    waiting = started(answer=False)
    device = waiting.device
    assert (device.tried, device.sent, device.status) == ([MINILAB], STARTED, "waiting for the device")
    receive(waiting, (*KNOB, 127))
    assert value(waiting, "Amp") == 0.25
    device.advance(FRAME)
    receive(waiting, BANK)
    device.advance(5 * TRY)
    assert (device.tried, device.ports, device.status) == ([MINILAB], MINILAB, "ready")


def test_a_ready_device_gets_the_pad_colours_the_knob_value_then_the_display_text() -> None:
    assert started().device.sent == [*STARTED, PAD_1_DIM, *PADS_OFF, KNOB_1_SET, TITLE]


def test_a_knob_sends_positions_and_nothing_goes_back_to_the_device() -> None:
    rig = started()
    sent = len(rig.device.sent)
    receive(rig, (*KNOB, 127))
    rig.host.flush()
    assert (value(rig, "Amp"), rig.device.sent[sent:]) == (1.0, [])


def test_the_main_encoder_steps_alike_left_and_right_two_ticks_when_turned_fast() -> None:
    rig = started()
    receive(rig, (*MAIN, 65))
    assert value(rig, "Seed") == pytest.approx(0.5 + 1 / 127)
    receive(rig, (*MAIN, 62))
    assert value(rig, "Seed") == pytest.approx(0.5)
    receive(rig, (*MAIN, 61))
    assert value(rig, "Seed") == pytest.approx(0.5 - 2 / 127)
    receive(rig, (*MAIN, 66))
    assert value(rig, "Seed") == pytest.approx(0.5)


def test_a_pad_press_flips_its_toggle_lights_its_pad_full_and_the_release_does_nothing() -> None:
    rig = started()
    sent = len(rig.device.sent)
    receive(rig, (*PAD, 100), (*PAD_OFF, 0))
    rig.host.flush()
    assert (value(rig, "Flag"), rig.device.sent[sent:]) == (1.0, [PAD_1_FULL])
    receive(rig, (*PAD, 40))
    assert value(rig, "Flag") == 0.0


def test_the_page_note_follows_the_page_on_line_2_cut_at_16_characters() -> None:
    line = b"Page 1 / 2 Layer"
    assert DEVICES["minilab3"].title("Live", "Page 1 / 2", "Layer 2 Draft 1234567890") == [
        (*TITLE[:20], *line, 0x00, 0xF7)]
