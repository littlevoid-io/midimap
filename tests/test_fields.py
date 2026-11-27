"""What the core host does on a page turn of its own, and on a field of the store its program changed and reported
(`core/fields.py`): binds, the `state` message, recalls and the end of Follow."""
from __future__ import annotations

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.core.events import Input
from littlelib.midi.mapper.core.fields import changed
from littlelib.midi.mapper.core.messages import receive
from littlelib.midi.mapper.core.rows import Row

from .edit_world import Desk
from .preset_world import World

ROWS = [Row("k1", "noise1:Amp", 1), Row("k1", "noise1:Seed", 2), Row("pagedown", "page.next")]


@pytest.fixture
def desk() -> Desk:
    return Desk(ROWS, noise1={"Amp": 0.0, "Seed": 0.5})


def kinds(desk: Desk) -> list[str]:
    """The messages the pages got, once the frame ended."""
    desk.surface.end()
    return [message["type"] for message in desk.surface.messages]


@pytest.mark.parametrize("turn", ["device", "panel"])
def test_a_page_turn_binds_the_page_once_and_sends_the_state_once(desk: Desk, turn: str) -> None:
    desk.surface.end()
    binds, desk.surface.messages = len(desk.surface.binds), []
    if turn == "device":
        desk.host.input(Input("pagedown", 1.0))
    else:
        receive(desk.host, {"type": "page", "step": 1})
    desk.host.input(Input("k1", 0.25))
    assert (desk.store.page, len(desk.surface.binds) - binds) == (2, 1)
    assert desk.registry.owners[0].pars["Seed"].value == 0.25
    assert kinds(desk) == ["state"]


def test_an_undone_page_move_shows_and_binds_the_page_shown_before(desk: Desk) -> None:
    desk.undo.commit(desk.host.pages.move(1, 2))
    assert desk.store.page == 2
    desk.history.undo()
    desk.host.input(Input("k1", 0.25))
    assert (desk.store.page, desk.registry.owners[0].pars["Amp"].value) == (1, 0.25)


def test_a_reported_page_binds_it_and_a_report_of_the_page_shown_binds_nothing(desk: Desk) -> None:
    binds = len(desk.surface.binds)
    changed(desk.host, "Page")
    desk.store.page = 2
    changed(desk.host, "Page")
    changed(desk.host, "Page")
    assert len(desk.surface.binds) - binds == 1
    desk.store.page = 9
    changed(desk.host, "Page")
    assert desk.store.page == 3


def test_a_reported_layer_binds_the_layer_shown_and_sends_the_state() -> None:
    desk = Desk([Row("k1", "noise1:Amp"), Row("k1", "noise1:Seed", layer=2)], noise1={"Amp": 0.0, "Seed": 0.5})
    desk.surface.end()
    desk.surface.messages = []
    desk.store.layer = 2
    changed(desk.host, "Layer")
    desk.host.input(Input("k1", 0.25))
    assert (desk.registry.owners[0].pars["Seed"].value, kinds(desk)) == (0.25, ["bindings", "state"])


def test_a_reported_preset_is_recalled_and_one_left_as_it_is_recalls_nothing() -> None:
    world = World([Row("k1", "noise1:Amp")])
    world.write("intro", [Row("k3", "geo1:Tx")], {"geo1:Tx": "0.7"})
    world.store.preset = "intro"
    changed(world.host, "Preset")
    changed(world.host, "Preset")
    assert (world.presets.current, world.geo.pars["Tx"].value, len(world.history.steps)) == ("intro", 0.7, 1)


def test_a_reported_end_of_follow_removes_the_auto_group_and_marks_send_the_state(desk: Desk) -> None:
    desk.registry.selected = desk.registry.owners[0]
    desk.map.followed.track(1, "k3")
    desk.bind()
    changed(desk.host, "Followselection")
    assert (desk.map.followed.groups(), [name for name, _ in desk.history.steps]) == ([], ["Remove auto-map"])
    desk.surface.end()
    desk.surface.messages = []
    changed(desk.host, "Changemarks")
    assert kinds(desk) == ["state"]
