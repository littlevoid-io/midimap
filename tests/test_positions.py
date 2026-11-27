"""Encoder positions sent to the device (`core/live.py`, `Session.syncs`), on the device in memory and its clock: the
start sends them once the device answered, a resend (`relight`, a reconnect) sends them again."""
from __future__ import annotations

import pytest  # type: ignore[import-not-found]

import midimap.devices.lcxl3.driver as lcxl3
from midimap.core.connection import SETTLE
from midimap.core.rows import Row
from midimap.devices.catalog import DEVICES
from midimap.drivers.midi import Message

from .edit_world import DAW_ON, Desk

FRAME = 1 / 60


@pytest.fixture
def desk() -> Desk:
    """Started at 0 and ready one frame later, `k1` at 0.5 and `k2` at 0.25."""
    return Desk([Row("k1", "noise1:Amp"), Row("k2", "noise1:Seed")], noise1={"Amp": 0.5, "Seed": 0.25})


def positions(desk: Desk) -> list[Message]:
    """The position messages of `k1` and `k2` at the positions of their states."""
    controls = {control.name: control for control in desk.host.controls}
    states = [state for state in desk.host.session.states(desk.host.read) if state.control in ("k1", "k2")]
    messages = [message for state in states for message in DEVICES["lcxl3"].position(controls[state.control], state.position or 0)]
    assert messages == [(lcxl3.ANALOG, 13, 64), (lcxl3.ANALOG, 14, 32)]
    return messages


def test_the_start_sends_the_positions_once_the_device_answered(desk: Desk) -> None:
    assert all(message in desk.device.sent for message in positions(desk))


def test_a_relight_sends_the_positions_again(desk: Desk) -> None:
    desk.device.sent.clear()
    desk.host.relight()
    assert all(message in desk.device.sent for message in positions(desk))


def test_a_reconnect_sends_the_positions_again_once_the_device_answered(desk: Desk) -> None:
    desk.host.reconnect()
    desk.device.advance(SETTLE)
    desk.device.sent.clear()
    desk.device.advance(FRAME)
    desk.host.receive(DAW_ON, desk.device.now())
    assert all(message in desk.device.sent for message in positions(desk))
