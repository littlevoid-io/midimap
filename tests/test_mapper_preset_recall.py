"""Recall and reset on stand-ins for the TD objects (`preset_world.py`): the map is bound before the values are
applied, one undo step brings map, values and the current preset back; marks, warnings and device actions."""
from __future__ import annotations

from pathlib import Path

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.core.events import State
from littlelib.midi.mapper.core.lights import Light
from littlelib.midi.mapper.core.rows import Row
from mapper_helpers import lcxl3
from preset_world import World, built
from stand_ins import ParMode

ROWS = [Row("k1", "noise1:Amp"), Row("k2", "noise1:Seed")]
INTRO = [Row("k1", "noise1:Amp"), Row("k3", "geo1:Tx")]
PROFILE = lcxl3()


@pytest.fixture
def world(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> World:
    world = built(tmp_path, monkeypatch, ROWS)
    world.write("intro", INTRO, {"noise1:Amp": "0.2", "geo1:Tx": "0.7"})
    return world


def marks(world: World, states: list[State] | None = None) -> dict[str, list[str]]:
    """The preset marks (`changed`, `warning`) of each control in the state table."""
    lit = world.presets.marks.lit(states or [])
    return {row[0]: row[-2:] for row in world.presets.marks.cells(PROFILE, lit)[1:]}


def values(world: World) -> tuple[float, float, float]:
    return world.noise.par.Amp.val, world.noise.par.Seed.val, world.geo.par.Tx.val


def test_a_recall_binds_the_map_then_applies_the_values_and_undo_brings_all_back(world: World) -> None:
    world.mapper.par.Page.val = 2
    world.undo.commit(world.presets.recall("intro"))
    assert (world.map.rows, values(world)) == (INTRO, (0.2, 1.0, 0.7))
    assert (world.presets.current, world.mapper.par.Preset.val, world.mapper.par.Page.val) == ("intro", "intro", 1)
    world.steps.undo()
    assert (world.map.rows, values(world)) == (ROWS, (0.5, 1.0, 0.0))
    assert (world.presets.current, world.mapper.par.Preset.val, world.mapper.par.Page.val) == ("", "", 2)


def test_a_recall_and_its_undo_bind_once_each_and_leave_the_table_unchanged(world: World) -> None:
    for step in (lambda: world.undo.commit(world.presets.recall("intro")), world.steps.undo, world.steps.redo):
        binds = world.binds
        step()
        assert (world.binds - binds, world.map.unchanged()) == (1, True)
    world.write("same", INTRO, {"noise1:Amp": "0.3"})
    binds = world.binds
    world.undo.commit(world.presets.recall("same"))
    assert (world.binds - binds, world.map.rows) == (1, INTRO)


def test_a_table_edited_by_hand_or_invalid_is_not_unchanged(world: World) -> None:
    world.mapper.table.replaceRow(1, ["k1", "geo1:Tx"])
    assert not world.map.unchanged()
    world.mapper.table.replaceRow(1, ["k1", "geo1:Tx", "x"])
    assert not world.map.unchanged()
    world.mapper.table.lines = []
    assert not world.map.unchanged()


def test_a_recall_warns_of_the_values_it_could_not_apply_until_they_can_be(world: World) -> None:
    rows = [*ROWS, Row("k4", "gone1:X")]
    world.write("intro", rows, {"noise1:Amp": "0.2", "noise1:Seed": "3", "gone1:X": "1"})
    world.noise.par.Seed.mode = ParMode.EXPRESSION
    world.undo.commit(world.presets.recall("intro"))
    assert world.presets.note == "Preset intro: skipped noise1:Seed gone1:X"
    assert [marks(world)[name] for name in ("k1", "k2", "k4")] == [["", ""], ["", "driven"], ["", "missing"]]
    world.noise.par.Seed.mode = ParMode.CONSTANT
    assert [marks(world)[name] for name in ("k2", "k4")] == [["", ""], ["", "missing"]]
    world.map.rows = [*ROWS, Row("k5", "gone1:X")]
    assert marks(world)["k5"] == ["", ""]


def test_a_value_or_the_map_that_differs_is_marked(world: World) -> None:
    world.undo.commit(world.presets.recall("intro"))
    first = [State("k1", "Amp", "", 0.2, "ffffff", "", "noise1:Amp", light=Light("float"))]
    assert (marks(world, first)["k1"], world.presets.marks.differs) == (["", ""], False)
    world.noise.par.Amp.val = 0.9
    assert (marks(world, first)["k1"], world.presets.marks.differs) == (["1", ""], True)
    world.noise.par.Amp.val = 0.2
    world.map.rows = [INTRO[1], INTRO[0]]
    world.bind()
    assert (marks(world, first)["k1"], world.presets.marks.differs) == (["", ""], False)
    world.map.rows = INTRO[:1]
    world.bind()
    assert (marks(world, first)["k1"], world.presets.marks.differs) == (["", ""], True)


def test_a_reset_of_controls_brings_back_their_preset_values_as_one_undo_step(world: World) -> None:
    world.undo.commit(world.presets.recall("intro"))
    world.noise.par.Amp.val = 0.9
    planned = world.presets.revert(["noise1:Amp", "noise1:Seed"])
    assert planned is not None and planned.values == ({"noise1:Amp": "0.9"}, {"noise1:Amp": "0.2"})
    world.undo.commit(planned)
    assert (values(world)[0], world.presets.current) == (0.2, "intro")
    world.steps.undo()
    assert (values(world)[0], world.presets.current) == (0.9, "intro")
    assert world.presets.revert(["noise1:Seed"]) is None


def test_reset_recalls_the_current_preset(world: World) -> None:
    assert world.presets.reset() is None
    world.undo.commit(world.presets.recall("intro"))
    world.geo.par.Tx.val = 0.1
    world.undo.commit(world.presets.reset())
    assert values(world)[2] == 0.7


def test_device_actions_step_through_the_presets_by_name(world: World) -> None:
    world.write("outro", ROWS, {})
    steps = []
    for action in ("preset.next", "preset.next", "preset.next", "preset.previous", "preset.intro"):
        planned = world.presets.act(action)
        steps.append(None if planned is None else planned.preset)
        world.undo.commit(planned)
    assert steps == [("", "intro"), ("intro", "outro"), ("outro", "intro"), ("intro", "outro"), ("outro", "intro")]
    assert (world.presets.act("preset.gone"), world.presets.note) == (None, "No preset gone")


def test_a_pick_of_preset_recalls_another_preset_only(world: World) -> None:
    assert world.presets.pick("") is None
    world.undo.commit(world.presets.pick("intro"))
    assert (world.presets.pick("intro"), world.presets.current) == (None, "intro")


def test_a_preset_button_is_lit_while_its_preset_is_current(world: World) -> None:
    button = [State("b1", "intro", "", None, "ffffff", "", "preset.intro", light=Light("action"))]
    assert world.presets.marks.lit(button)[0].position == 0.0
    world.undo.commit(world.presets.recall("intro"))
    assert world.presets.marks.lit(button)[0].position == 1.0
