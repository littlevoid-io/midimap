"""Another host on the device (`core/sharing.py`) in the core host, on the device in memory and its clock: identity
requests every period, the own answers not counted, a foreign answer or request shown in the status until it is gone."""
from __future__ import annotations

import littlelib.midi.mapper.drivers.lcxl3 as lcxl3
import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.core.rows import Row
from littlelib.midi.mapper.core.sharing import ANSWER, GONE, PERIOD, SHARED
from littlelib.midi.mapper.drivers.generic import Generic, Report
from littlelib.midi.mapper.drivers.identity import REQUEST, decode
from littlelib.midi.mapper.drivers.settings import Settings

from .edit_world import Desk

FRAME = 1 / 60
# The answer of the XL3 to an identity request, as received in TouchDesigner (2026-11-26).
ANSWERED = (0xF0, 0x7E, 0x00, 0x06, 0x02, 0x00, 0x20, 0x29, 0x48, 0x01, 0x00, 0x01, 0x01, 0x02, 0x0C, 0x1B, 0xF7)
SHARING = f"ready, {SHARED}"


@pytest.fixture
def desk() -> Desk:
    """Started at 0 and ready one frame later; the answer to the request of the start comes then too."""
    desk = Desk([Row("k1", "noise1:Amp")], noise1={"Amp": 0.0})
    desk.host.receive(ANSWERED, desk.device.now())
    return desk


def receive(desk: Desk, message: tuple[int, ...], after: float = FRAME) -> None:
    desk.device.advance(after)
    desk.host.receive(message, desk.device.now())


def requests(desk: Desk) -> int:
    return desk.device.sent.count(REQUEST)


def test_identity_requests_and_answers_decode_with_any_device_id() -> None:
    assert decode(REQUEST) == Report("identity", 1)
    assert decode(ANSWERED) == Report("identity", 2)
    assert lcxl3.decode({}, ANSWERED) == Report("identity", 2)
    assert decode((0xF0, 0x7E, 0x7F, 0x06, 0x03, 0xF7)) is None
    assert decode((0xF0, 0x00, 0x20, 0x29, 0x02, 0x15, 0x04, 0x35, 0x7F, 0xF7)) is None


def test_the_start_asks_after_the_start_messages_and_its_own_answer_is_not_counted(desk: Desk) -> None:
    start = lcxl3.start(desk.host.controls)
    assert desk.device.sent[:len(start) + 1] == [*start, REQUEST]
    assert (desk.device.status, desk.host.connection.sharing.shared) == ("ready", False)


def test_a_host_asks_every_period(desk: Desk) -> None:
    desk.device.advance(PERIOD)
    desk.device.advance(PERIOD)
    assert requests(desk) == 3


@pytest.mark.parametrize("message", [ANSWERED, REQUEST], ids=["answer", "request"])
def test_an_answer_not_asked_for_or_a_request_received_shows_another_host(desk: Desk, message: tuple[int, ...]) -> None:
    desk.surface.messages = []
    receive(desk, message)
    assert (desk.device.status, desk.host.connection.status) == (SHARING, SHARING)
    desk.surface.end()
    assert [message["status"] for message in desk.surface.messages if message["type"] == "state"] == [SHARING]


def test_a_second_answer_to_one_request_is_another_host(desk: Desk) -> None:
    desk.device.advance(PERIOD)
    receive(desk, ANSWERED)
    assert desk.device.status == "ready"
    receive(desk, ANSWERED)
    assert desk.device.status == SHARING


def test_an_answer_later_than_its_request_by_answer_seconds_is_another_host(desk: Desk) -> None:
    desk.device.advance(PERIOD)
    receive(desk, ANSWERED, ANSWER + FRAME)
    assert desk.device.status == SHARING


def test_the_note_goes_at_the_first_request_gone_seconds_after_the_last_sign(desk: Desk) -> None:
    receive(desk, REQUEST)
    for _ in range(int(GONE // PERIOD)):
        desk.device.advance(PERIOD)
    assert desk.device.status == SHARING
    desk.device.advance(PERIOD)
    assert desk.device.status == "ready"


def test_a_note_of_the_host_keeps_the_note_of_another_host(desk: Desk) -> None:
    receive(desk, REQUEST)
    desk.host.connection.note("bad table")
    assert desk.device.status == f"bad table, {SHARED}"
    desk.host.load(desk.host.profile, desk.host.controls)
    assert desk.device.status == SHARING


def test_a_release_and_a_reconnect_stop_the_requests_and_the_note(desk: Desk) -> None:
    receive(desk, REQUEST)
    desk.store.flags["Active"] = False
    desk.host.start()
    assert desk.device.status == "off"
    sent = requests(desk)
    desk.device.advance(PERIOD)
    receive(desk, REQUEST)
    assert (requests(desk), desk.device.status) == (sent, "off")
    desk.store.flags["Active"] = True
    desk.host.start()
    receive(desk, REQUEST)
    desk.host.reconnect()
    assert desk.device.status == "reconnecting"


def test_a_sign_received_at_the_start_is_a_leftover(desk: Desk) -> None:
    desk.host.start()
    desk.host.receive(REQUEST, desk.device.now())
    assert desk.host.connection.sharing.shared is False


def test_a_generic_driver_does_not_ask() -> None:
    assert Generic(Settings()).IDENTIFY is False


def test_an_ended_host_asks_no_more(desk: Desk) -> None:
    desk.host.connection.sharing.end()
    desk.device.advance(PERIOD)
    desk.device.advance(PERIOD)
    assert requests(desk) == 1
