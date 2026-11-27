"""The actions of the menu of a button (`core/actions.py` `available`, `core/menu.py`): what `state.actions` lists, an
`update` with `action` that binds one on every page of the layer shown, or of the Shift layer, and `state.shifts`. The actions of a source
(`Param.action`): Follow leaves them out, a drop binds them on buttons only."""
from __future__ import annotations

from typing import TYPE_CHECKING, cast

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.core.actions import SHIFTED, Listed, available
from littlelib.midi.mapper.core.drops import Dropped, planned
from littlelib.midi.mapper.core.menu import shifts
from littlelib.midi.mapper.core.messages import receive, stateOf
from littlelib.midi.mapper.core.notes import BUTTONS, PINNED
from littlelib.midi.mapper.core.params import Param
from littlelib.midi.mapper.core.rows import Row

from .edit_world import Desk

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.protocol import Changes, Drop, Properties, Update


@pytest.fixture
def desk() -> Desk:
    """`noise1` with the flagged action `Fire` (source `Noise`), the pulse `Kick` and the float `Amp`; `b3` pinned to
    `Kick`."""
    desk = Desk([Row("b2", "noise1:Kick", page=2), Row("b3", "noise1:Kick", pin=True)],
                noise1={"Fire": 0.0, "Kick": 0.0, "Amp": 0.0})
    pars = desk.registry.owners[0].pars
    pars["Fire"].shape = Param("", "Fire", "pulse", group="Noise", action=True)
    pars["Kick"].shape = Param("", "Kick", "pulse")
    desk.bind()
    return desk


def updating(control: str, properties: Properties) -> Update:
    return {"type": "update", "target": {"kind": "control", "name": control}, "properties": properties}


def update(desk: Desk, control: str, action: str, shift: bool = False) -> None:
    receive(desk.host, updating(control, {"action": action, "shift": shift}))


def test_the_built_in_actions_come_by_section_then_those_of_the_sources() -> None:
    source = Listed("scene:version.save", "Save", "Versions")
    listed = available(["intro"], 2, [source])
    assert [item.source for item in listed][:4] == ["Pages"] * 4
    assert {"layer.shift", "layer.1", "layer.3"} <= {item.target for item in listed if item.source == "Layers"}
    assert "layer.4" not in {item.target for item in listed}
    assert (listed[-2], listed[-1]) == (Listed("preset.intro", "intro", "Presets"), source)


def test_the_state_lists_the_flagged_pulses_of_the_sources_only(desk: Desk) -> None:
    actions = stateOf(desk.host)["actions"]
    assert actions[-1] == {"target": "noise1:Fire", "label": "Fire", "source": "Noise"}
    assert "noise1:Kick" not in {action["target"] for action in actions}


def test_an_action_from_the_menu_binds_every_page_of_the_layer_shown_in_one_step(desk: Desk) -> None:
    update(desk, "b2", action="noise1:Fire")
    assert [(row.control, row.target, row.page) for row in desk.map.all if row.control == "b2"] == [
        ("b2", "noise1:Fire", None)]
    update(desk, "b1", action="page.next")
    assert Row("b1", "page.next") in desk.map.all
    assert len(desk.history.steps) == 2


def test_an_action_on_the_shift_layer_and_its_removal(desk: Desk) -> None:
    update(desk, "b2", action="layer.2", shift=True)
    assert Row("b2", "layer.2", layer=SHIFTED) in desk.map.all
    assert Row("b2", "noise1:Kick", page=2) in desk.map.all
    update(desk, "b2", action="", shift=True)
    assert all(row.layer != SHIFTED or row.control != "b2" for row in desk.map.all)


def test_the_state_tells_the_shift_action_of_each_button(desk: Desk) -> None:
    assert stateOf(desk.host)["shifts"] == {}
    update(desk, "b2", action="layer.2", shift=True)
    assert stateOf(desk.host)["shifts"] == {"b2": "layer.2"}


def test_a_shift_action_is_the_row_on_every_page_of_the_shift_layer() -> None:
    rows = [Row("b1", "page.next", layer=SHIFTED), Row("b2", "noise1:Kick", page=2, layer=SHIFTED),
            Row("b3", "page.next")]
    assert shifts(rows) == {"b1": "page.next"}


def test_an_encoder_a_pinned_button_and_an_unknown_action_refuse(desk: Desk) -> None:
    before = list(desk.map.all)
    for control, action in (("k1", "page.next"), ("b3", "page.next"), ("b1", "noise1:Kick"), ("b1", "page.nowhere")):
        update(desk, control, action=action)
    assert desk.map.all == before
    for control, note in (("k1", BUTTONS), ("b3", PINNED)):
        receive(desk.host, {"type": "preview", "id": 1, "edit": updating(control, {"action": "page.next"})})
        answer = cast("Changes", desk.surface.messages[-1])
        assert (answer["note"], answer["refused"]) == (note, True)


def dropped(desk: Desk, name: str, control: str) -> None:
    """Drops the par `name` of `noise1` on `control`."""
    pars = desk.registry.owners[0].pars
    drop: Drop = {"type": "drop", "control": control, "insert": False}
    plan = planned(desk.host, drop, Dropped([pars[name]], []), [])
    if plan is not None:
        desk.undo.commit(plan)


def test_follow_maps_the_pars_of_its_operator_but_not_its_actions(desk: Desk) -> None:
    desk.registry.selected = desk.registry.owners[0]
    desk.map.followed.track(1, "b1")
    desk.bind()
    assert [row.target for row in desk.map.followed.groups()[0].rows] == ["noise1:Amp"]


def test_a_dropped_action_binds_on_a_button_and_is_refused_on_an_encoder(desk: Desk) -> None:
    dropped(desk, "Fire", "k1")
    assert all(row.target != "noise1:Fire" for row in desk.map.all)
    dropped(desk, "Kick", "k1")
    dropped(desk, "Fire", "b1")
    assert {("k1", "noise1:Kick"), ("b1", "noise1:Fire")} <= {(row.control, row.target) for row in desk.map.all}


def test_a_dropped_operator_puts_its_actions_on_buttons(desk: Desk) -> None:
    desk.undo.commit(desk.host.groups.add([desk.registry.owners[0]], "k1"))
    kinds = {control.name: control.kind for control in desk.map.controls}
    assert {kinds[row.control] for row in desk.map.all if row.target == "noise1:Fire"} == {"button"}
