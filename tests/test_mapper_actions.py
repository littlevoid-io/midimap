"""The actions of page `Actions`: their pars, names and lights; on stand-ins for the TD objects (`preset_world.py`)
`preset.new`, `preset.save` and `preset.reset` through `Presets.act`, and a drop of an action par of the mapper."""
from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.comp.edits import Edits
from littlelib.midi.mapper.core.actions import ACTION_PARS, ACTIONS, presetName
from littlelib.midi.mapper.core.events import State
from littlelib.midi.mapper.core.lights import Light
from littlelib.midi.mapper.core.marks import lighted
from littlelib.midi.mapper.core.names import RESERVED
from littlelib.midi.mapper.core.params import action
from littlelib.midi.mapper.core.rows import Row, parseMap
from littlelib.midi.mapper.panel.drags import Drags
from littlelib.midi.mapper.panel.drops import Dropped, planned
from littlelib.midi.mapper.panel.notes import BUTTONS, MAPPER_PARS, PERFORM
from mapper_helpers import lcxl3
from preset_world import World, built
from stand_ins import Operator, Parameter, Value

if TYPE_CHECKING:
    from littlelib.midi.mapper.comp.plans import Plan
    from littlelib.midi.mapper.core.protocol import Drop
    from littlelib.midi.mapper.mapper import MapperExt

ROWS = [Row("k1", "noise1:Amp"), Row("k2", "noise1:Seed")]


@pytest.fixture
def world(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> World:
    world = built(tmp_path, monkeypatch, ROWS)
    world.write("intro", ROWS, {"noise1:Amp": "0.2", "noise1:Seed": "1"})
    return world


def dropping(world: World, name: str, control: str, owner: Operator | None = None, mode: str = "edit") -> Plan | None:
    """The plan of a drop of the par `name` of `owner` (default: the mapper) on `control` of page 1, in `mode`."""
    world.map.load(lcxl3())
    world.mapper.par.Panelmode = Value(mode)
    edits = Edits(cast("COMP", world.mapper), world.map)
    mapper = SimpleNamespace(ownerComp=world.mapper, Map=world.map, Edits=edits)
    par = Parameter(owner or world.mapper, name, 0.0)
    drop: Drop = {"type": "drop", "control": control, "insert": False}
    return planned(cast("MapperExt", mapper), drop, Dropped(cast("list[Par]", [par]), []), [])


def test_new_save_and_reset_are_actions_with_pars_and_reserved_names() -> None:
    rows = parseMap([["control", "target"], ["b1", "preset.new"], ["b2", "preset.save"], ["b3", "preset.reset"]])
    assert [action(row).label for row in rows] == ["New preset", "Save preset", "Reset preset"]
    assert [presetName(row.target) for row in rows] == ["", "", ""]
    assert (ACTION_PARS["Pagenext"], ACTION_PARS["Presetprevious"], ACTION_PARS["Presetsave"]) == (
        "page.next", "preset.previous", "preset.save")
    assert sorted(ACTION_PARS.values()) == sorted(ACTIONS)
    assert not {"Pageadd", "Pageremove"} & set(ACTION_PARS)
    assert RESERVED == ("next", "previous", "new", "save", "reset")


def test_save_and_reset_buttons_light_while_the_mapper_differs() -> None:
    states = [State(f"b{index}", "", "", None, "ffffff", "", target, light=Light("action"))
              for index, target in enumerate(("preset.save", "preset.reset", "preset.new"))]
    on, off = lighted(states, "intro", True), lighted(states, "intro", False)
    assert [(state.position, state.light) for state in on[:2]] == [(1.0, Light("toggle"))] * 2
    assert [state.position for state in off[:2]] == [0.0, 0.0]
    assert (on[2], off[2]) == (states[2], states[2])


def test_new_saves_the_mapper_as_a_preset_that_becomes_current(world: World) -> None:
    world.noise.par.Amp.val = 0.3
    assert world.presets.act("preset.new") is None
    assert (world.presets.current, world.mapper.par.Preset.val, world.presets.names) == ("preset01", "preset01",
                                                                                         ["intro", "preset01"])
    assert "noise1:Amp\t0.3\n" in world.text("preset01.values.tsv")
    assert "noise1:Amp\t0.3\n" in world.text("_live.values.tsv")


def test_save_writes_the_current_preset_and_does_nothing_in_the_live_state(world: World) -> None:
    assert world.presets.act("preset.save") is None
    assert sorted(file.name for file in world.folder.iterdir()) == ["intro.map.tsv", "intro.values.tsv"]
    world.undo.commit(world.presets.recall("intro"))
    world.noise.par.Amp.val = 0.6
    assert world.presets.act("preset.save") is None
    assert "noise1:Amp\t0.6\n" in world.text("intro.values.tsv")


def test_reset_recalls_the_current_preset_as_one_undo_step(world: World) -> None:
    assert world.presets.act("preset.reset") is None
    world.undo.commit(world.presets.recall("intro"))
    world.noise.par.Amp.val = 0.6
    world.undo.commit(world.presets.act("preset.reset"))
    assert (world.noise.par.Amp.val, world.presets.current) == (0.2, "intro")
    world.steps.undo()
    assert world.noise.par.Amp.val == 0.6


def test_a_dropped_action_par_binds_its_action_on_a_button(world: World) -> None:
    planned = dropping(world, "Presetnext", "b1")
    assert planned is not None and planned.name == "Map action"
    assert [(row.control, row.target, row.page) for row in planned.after[0] if row.control == "b1"] == [
        ("b1", "preset.next", 1)]


def test_an_action_par_on_an_encoder_is_refused_with_a_note(world: World) -> None:
    planned = dropping(world, "Presetsave", "k3")
    assert planned is not None and (planned.note, planned.changes()) == (BUTTONS, False)


def test_other_pars_of_the_mapper_are_refused_with_a_note_and_others_bind_as_parameters(world: World) -> None:
    refused = dropping(world, "Page", "b1")
    assert refused is not None and (refused.note, refused.changes()) == (MAPPER_PARS, False)
    planned = dropping(world, "Tx", "k3", world.geo)
    assert planned is not None and Row("k3", "geo1:Tx", 1) in [row._replace(color=None) for row in planned.after[0]]


@pytest.mark.parametrize(("name", "control", "geo"),
                         [("Tx", "k3", True), ("Presetnext", "b1", False), ("Page", "b1", False)])
def test_a_drop_in_perform_is_refused_with_a_note(world: World, name: str, control: str, geo: bool) -> None:
    planned = dropping(world, name, control, world.geo if geo else None, mode="perform")
    assert planned is not None and (planned.note, planned.changes()) == (PERFORM, False)


def test_a_drag_of_pars_marks_an_insert_unless_its_drop_is_refused(world: World) -> None:
    sent: list[dict[str, object]] = []
    drags = Drags(lambda message: sent.append(dict(message)), lambda: cast("MapperExt", SimpleNamespace(
        ownerComp=world.mapper)))
    for owner, mode in ((world.geo, "edit"), (world.mapper, "edit"), (world.geo, "perform")):
        world.mapper.par.Panelmode = Value(mode)
        drags.hovered = Dropped(cast("list[Par]", [Parameter(owner, "Tx", 0.0)]), [])
        drags.point(0.5, 0.5)
    assert [message["insert"] for message in sent] == [True, False, False]
