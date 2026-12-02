"""Value writes of control input as undo steps (`core/gestures.py`): one step per gesture while `Undovalues` is on."""
from __future__ import annotations

import pytest  # type: ignore[import-not-found]

from midimap.core.events import Input
from midimap.core.gestures import GAP, SPAN
from midimap.core.registry import Parameter
from midimap.core.rows import Row

from .edit_world import Desk

ROWS = [Row("k1", "noise1:Amp"), Row("k2", "noise1:Seed")]


@pytest.fixture
def desk() -> Desk:
    made = Desk(ROWS, noise1={"Amp": 0.0, "Seed": 0.5})
    made.store.flags["Undovalues"] = True
    return made


def pars(desk: Desk) -> dict[str, Parameter]:
    return desk.registry.owners[0].pars


def test_writes_less_than_the_gap_apart_are_one_step_that_undo_and_redo_bring_back(desk: Desk) -> None:
    for value in (0.25, 0.5):
        desk.host.input(Input("k1", value))
        desk.device.advance(GAP / 2)
    assert [name for name, _ in desk.history.steps] == ["Set noise1:Amp"]
    desk.history.undo()
    assert pars(desk)["Amp"].value == 0.0
    desk.history.redo()
    assert pars(desk)["Amp"].value == 0.5


def test_another_target_has_its_own_step_and_does_not_end_the_first(desk: Desk) -> None:
    for value in (0.25, 0.5):
        desk.host.input(Input("k1", value))
        desk.host.input(Input("k2", value + 0.25))
    assert [name for name, _ in desk.history.steps] == ["Set noise1:Amp", "Set noise1:Seed"]
    desk.history.undo()
    assert (pars(desk)["Amp"].value, pars(desk)["Seed"].value) == (0.5, 0.5)


def test_a_gesture_longer_than_the_span_is_more_than_one_step(desk: Desk) -> None:
    for index in range(8):
        desk.host.input(Input("k1", (index + 1) / 8))
        desk.device.advance(SPAN / 6)
    assert len(desk.history.steps) == 2
    desk.history.undo()
    assert pars(desk)["Amp"].value == 6 / 8


def test_a_write_after_the_gap_an_undo_or_an_action_starts_a_step(desk: Desk) -> None:
    desk.host.input(Input("k1", 0.25))
    desk.device.advance(GAP + 0.1)
    desk.host.input(Input("k1", 0.5))
    desk.history.undo()
    assert pars(desk)["Amp"].value == 0.25
    desk.host.input(Input("k1", 0.75))
    desk.host.act("page.next")
    desk.host.act("page.previous")
    desk.host.input(Input("k1", 1.0))
    assert len(desk.history.steps) == 3
    desk.history.undo()
    assert pars(desk)["Amp"].value == 0.75


def test_a_drive_of_the_page_is_a_step_and_an_unchanged_value_is_none(desk: Desk) -> None:
    desk.host.drive("k1", 0.0)
    assert desk.history.steps == []
    desk.host.drive("k1", 0.4)
    desk.history.undo()
    assert pars(desk)["Amp"].value == 0.0


def test_no_step_while_the_toggle_is_off(desk: Desk) -> None:
    desk.store.flags["Undovalues"] = False
    desk.host.input(Input("k1", 0.25))
    assert (pars(desk)["Amp"].value, desk.history.steps) == (0.25, [])


def test_a_step_of_a_replaced_host_does_nothing(desk: Desk) -> None:
    desk.host.input(Input("k1", 0.25))
    desk.history.alive = False
    desk.history.undo()
    assert pars(desk)["Amp"].value == 0.25
