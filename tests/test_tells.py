"""What the pages are told (`core/tells.py`): the `bindings` and `state` messages at the end of a frame of the host, at
most once each, and only when they changed unless an event asks for the state or a page connected."""
from __future__ import annotations

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.core.events import Input
from littlelib.midi.mapper.core.fields import changed
from littlelib.midi.mapper.core.messages import receive
from littlelib.midi.mapper.core.rows import Row

from .edit_world import Desk

ROWS = [Row("k1", "noise1:Amp", 1), Row("k1", "noise1:Seed", 2)]


@pytest.fixture
def desk() -> Desk:
    desk = Desk(ROWS, noise1={"Amp": 0.0, "Seed": 0.5})
    desk.surface.end()
    desk.surface.messages = []
    return desk


def told(desk: Desk) -> list[str]:
    """Ends the frame; the messages the pages got in it."""
    asked = len(desk.surface.frames)
    desk.surface.end()
    kinds: list[str] = [message["type"] for message in desk.surface.messages]
    desk.surface.messages = []
    assert asked <= 1
    return kinds


def test_inputs_of_one_frame_tell_the_pages_once_at_its_end(desk: Desk) -> None:
    for value in (0.1, 0.2, 0.3):
        desk.host.input(Input("k1", value))
    assert desk.surface.messages == []
    assert told(desk) == ["state"]


def test_a_frame_without_a_change_tells_nothing_and_an_asked_state_is_told_unchanged(desk: Desk) -> None:
    desk.host.flush()
    assert told(desk) == []
    receive(desk.host, {"type": "select", "controls": []})
    assert told(desk) == ["state"]


@pytest.mark.parametrize("name", ["Panelmode", "Changemarks"])
def test_a_field_change_tells_the_state_once(desk: Desk, name: str) -> None:
    changed(desk.host, name)
    assert told(desk) == ["state"]


def test_a_page_turn_tells_the_state_once(desk: Desk) -> None:
    receive(desk.host, {"type": "page", "step": 1})
    assert told(desk) == ["state"]


def test_an_edit_tells_the_bindings_then_the_state(desk: Desk) -> None:
    receive(desk.host, {"type": "act", "action": "remove", "target": {"kind": "control", "name": "k1"}, "control": "",
                        "insert": False, "page": 1})
    assert told(desk) == ["bindings", "state"]


def test_a_connected_page_gets_the_bindings_and_the_state_also_unchanged(desk: Desk) -> None:
    desk.host.tells.publish()
    desk.host.tells.publish()
    assert told(desk) == ["bindings", "state"]
