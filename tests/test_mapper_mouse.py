"""The mouse over the panel COMP (`panel/mouse.py`) on a stand-in for the Web Render TOP: what the page gets as
mouse events and as `pointer` messages, in `edit` and in `perform`. In `edit` a held drag gets both: a drive takes
the `pointer` messages, the other drags the mouse events."""
from __future__ import annotations

from types import SimpleNamespace
from typing import Any, cast

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.panel.mouse import Mouse

import __main__

REST = (0.0, 1.0)


class Render:
    """`interactMouse` records each call."""

    def __init__(self) -> None:
        self.calls: list[tuple[Any, ...]] = []

    def asType(self, kind: object) -> Render:
        return self

    def interactMouse(self, u: float, v: float, left: bool = False, wheel: int = 0) -> None:
        self.calls.append((u, v, left, wheel))


class World:
    def __init__(self, mode: str):
        self.render, self.mode = Render(), mode
        self.sent: list[Any] = []
        comp = SimpleNamespace(opex=lambda name: self.render)
        self.mouse = Mouse(cast("COMP", comp), self.sent.append, lambda: self.mode == "perform")


@pytest.fixture
def lent(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(__main__, "webrenderTOP", Render, raising=False)


def drag(world: World) -> None:
    """Press at (0.5, 0.5), move to the edge and beyond it, release outside the panel."""
    world.mouse.mouse((0.5, 0.5), (0.5, 0.5), True)
    world.mouse.mouse((0.5, 1.0), (0.5, 1.4), True)
    world.mouse.mouse((0.5, 1.0), (0.5, 1.6), True)
    world.mouse.mouse(REST, REST, False)


def test_a_drag_in_edit_reaches_the_page_as_mouse_events_held_at_the_edge_and_as_pointer_messages(lent: None) -> None:
    world = World("edit")
    drag(world)
    assert world.render.calls == [(0.5, 0.5, True, 0), (0.5, 1.0, True, 0), (*REST, False, 0)]
    assert world.sent == [{"type": "pointer", "u": 0.5, "v": 1.4}, {"type": "pointer", "u": 0.5, "v": 1.6}]


def test_a_drag_in_perform_moves_by_pointer_messages_and_is_released_where_it_was_pressed(lent: None) -> None:
    world = World("perform")
    drag(world)
    assert world.render.calls == [(0.5, 0.5, True, 0), (0.5, 0.5, False, 0), (*REST, False, 0)]
    assert world.sent == [{"type": "pointer", "u": 0.5, "v": 1.4}, {"type": "pointer", "u": 0.5, "v": 1.6}]


def test_the_same_mouse_twice_is_passed_once(lent: None) -> None:
    world = World("perform")
    world.mouse.mouse((0.2, 0.3), (0.2, 0.3), False)
    world.mouse.mouse((0.2, 0.3), (0.2, 0.3), False)
    world.mouse.mouse((0.2, 0.3), (0.2, 0.3), True)
    world.mouse.mouse((0.2, 0.4), (0.2, 0.4), True)
    world.mouse.mouse((0.2, 0.4), (0.2, 0.4), True)
    assert world.render.calls == [(0.2, 0.3, False, 0), (0.2, 0.3, True, 0)]
    assert world.sent == [{"type": "pointer", "u": 0.2, "v": 0.4}]


def test_the_wheel_turns_at_the_last_point_of_the_mouse_and_keys_are_told_once(lent: None) -> None:
    world = World("edit")
    world.mouse.mouse((0.2, 0.3), (0.2, 0.3), False, shift=True)
    world.mouse.mouse((0.2, 0.4), (0.2, 0.4), False, shift=True)
    world.mouse.wheel(-1)
    assert world.render.calls[-1] == (0.2, 0.4, False, -1)
    assert world.sent == [{"type": "keys", "ctrl": False, "shift": True}]
