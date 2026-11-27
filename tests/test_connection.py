"""The life of the device in the core host (`core/connection.py`) on the device in memory and its clock: start,
readiness by reports and their receive time, input while ready, reconnects that settle, and the status."""
from __future__ import annotations

import littlelib.midi.mapper.drivers.lcxl3 as lcxl3
import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.core.connection import SETTLE
from littlelib.midi.mapper.core.rows import Row

from .edit_world import DAW_ON, Desk

FRAME = 1 / 60
ENCODER = (0xBF, 13, 64)


@pytest.fixture
def desk() -> Desk:
    return Desk([Row("k1", "noise1:Amp")], noise1={"Amp": 0.0})


def restart(desk: Desk) -> None:
    """Starts the device again; the clock is where the start was."""
    desk.device.sent, desk.surface.messages = [], []
    desk.host.start()


def test_a_report_received_at_the_start_is_a_leftover_and_input_waits_for_the_answer(desk: Desk) -> None:
    restart(desk)
    assert desk.device.sent[:2] == [(0x9F, 12, 0), (0x9F, 12, 127)]
    assert (desk.device.status, desk.host.connection.ready) == ("waiting for the device", False)
    desk.host.receive(DAW_ON, desk.device.now())
    desk.host.receive(ENCODER, desk.device.now())
    assert (desk.host.connection.ready, desk.registry.owners[0].pars["Amp"].value) == (False, 0.0)
    desk.device.advance(FRAME)
    desk.host.receive(DAW_ON, desk.device.now())
    desk.host.receive(ENCODER, desk.device.now())
    assert (desk.device.status, desk.registry.owners[0].pars["Amp"].value) == ("ready", 0.5039370078740157)
    desk.surface.end()
    assert "state" in [message["type"] for message in desk.surface.messages]


@pytest.mark.parametrize(("mode", "ready"), [(1, True), (2, True), (0, False), (5, False)])
def test_the_host_modes_of_the_device_make_it_ready(desk: Desk, mode: int, ready: bool) -> None:
    desk.device.advance(FRAME)
    desk.host.receive((0xB6, 30, 0), desk.device.now())
    desk.host.receive((0xB6, 30, mode), desk.device.now())
    assert (desk.host.connection.ready, desk.device.status) == (ready, "ready" if ready else "device left host mode")


def test_device_changes_settle_into_one_start(desk: Desk) -> None:
    restart(desk)
    desk.host.reconnect()
    desk.device.advance(SETTLE / 2)
    desk.host.reconnect()
    assert (desk.device.ports, desk.device.status) == (("", ""), "reconnecting")
    desk.device.advance(SETTLE / 2)
    assert desk.device.status == "reconnecting"
    desk.device.advance(SETTLE / 2)
    assert desk.device.status == "waiting for the device"
    assert len([message for message in desk.device.sent if message == (0x9F, 12, 127)]) == 2


def test_a_device_off_is_released_and_one_not_connected_gets_nothing(desk: Desk) -> None:
    desk.store.flags["Active"] = False
    restart(desk)
    assert (desk.device.sent, desk.device.status) == (lcxl3.stop(), "off")
    desk.store.flags["Active"], desk.device.connected = True, False
    restart(desk)
    assert (desk.device.sent, desk.device.status) == ([], "device not connected")


def test_a_note_of_the_host_shows_until_a_load_shows_the_device_status_again(desk: Desk) -> None:
    desk.host.connection.note("bad table")
    assert (desk.device.status, desk.host.connection.status) == ("bad table", "bad table")
    desk.host.load(desk.host.profile, desk.host.controls)
    assert desk.device.status == "ready"


def test_a_load_binds_a_ready_device_again_and_a_restart_starts_it(desk: Desk) -> None:
    desk.device.sent = []
    desk.host.connect(restart=False)
    assert desk.device.sent and (0x9F, 12, 0) not in desk.device.sent
    desk.device.sent = []
    desk.host.connect(restart=True)
    assert (desk.device.sent[0], desk.host.connection.ready) == ((0x9F, 12, 0), False)
