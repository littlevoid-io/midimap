"""Copy and paste of bindings: the controls a paste lands on (vectors shared with the web port), the rows it writes,
and the clipboard on the ports in memory (`preset_world.py`) across a preset recall, with its undo step."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.comp.clipboard import EMPTY, Clipboard
from littlelib.midi.mapper.core.automap import Group
from littlelib.midi.mapper.core.clipboard import copied, landed, landing, pasted
from littlelib.midi.mapper.core.rows import Row
from mapper_helpers import lcxl3, vectors
from preset_world import World

CONTROLS = lcxl3()
ROWS = [Row("k1", "noise1:Amp", color="ff8000", group="noise1"), Row("k2", "noise1:Seed", low=0, high=10)]
INTRO = [Row("k3", "geo1:Tx", 1)]


@pytest.mark.parametrize("case", vectors("paste"))
def test_a_paste_keeps_the_places_of_the_copied_controls_within_a_kind(case: dict[str, Any]) -> None:
    assert landing(CONTROLS, case["sources"], case["start"], case["pins"]) == case["landing"]


def test_a_copy_takes_the_live_rows_of_the_page_and_auto_rows_without_their_group() -> None:
    manual = [Row("k1", "a:X"), Row("k1", "a:Y", 2), Row("k2", "a:Z", 1)]
    auto = Group("geo1", "k3", 2, (Row("k3", "geo1:Tx", 2),))
    assert copied(manual, [auto], {"k1", "k3"}, 2) == [Row("k1", "a:Y", 2), Row("k3", "geo1:Tx", 2)]


def test_a_paste_replaces_the_rows_of_the_page_on_its_controls_only() -> None:
    rows = [Row("k5", "a:Old", 1), Row("k5", "a:Every"), Row("k5", "a:Later", 2), Row("k1", "a:X", 1)]
    arrived = landed([Row("k1", "a:X", 1, color="ff8000")], CONTROLS, "k5", set())
    assert pasted(rows, arrived, CONTROLS, 1) == [
        Row("k5", "a:Every"), Row("k5", "a:Later", 2), Row("k1", "a:X", 1), Row("k5", "a:X", 1, color="ff8000")]


def test_a_pasted_pin_is_pinned_again_and_moves_the_rows_in_its_way() -> None:
    rows = [Row("k6", "a:Other", 2)]
    arrived = landed([Row("k1", "a:X", pin=True)], CONTROLS, "k6", set())
    assert pasted(rows, arrived, CONTROLS, 1) == [Row("k7", "a:Other", 2), Row("k6", "a:X", pin=True)]


@pytest.fixture
def world(tmp_path: Path) -> World:
    world = World(tmp_path, ROWS)
    world.map.controls = CONTROLS
    world.write("intro", INTRO, {"geo1:Tx": "0.7"})
    return world


def test_a_paste_before_a_copy_is_refused(world: World) -> None:
    planned = Clipboard(world.map).paste("")
    assert (planned.note, planned.changes()) == (EMPTY, False)


def test_a_copy_reaches_another_preset_and_its_paste_is_one_undo_step(world: World) -> None:
    clipboard = Clipboard(world.map)
    world.noise.pars["Amp"].value, world.noise.pars["Seed"].value = 0.3, 2.0
    clipboard.copy(["k1", "k2", "k9"])
    world.undo.commit(world.presets.recall("intro"))
    world.noise.pars["Amp"].value, world.noise.pars["Seed"].value = 0.9, 5.0
    world.undo.commit(clipboard.paste(""))
    pasted = [Row("k1", "noise1:Amp", 1, color="ff8000", group="noise1"), Row("k2", "noise1:Seed", 1, low=0, high=10)]
    assert (world.map.rows, world.noise.pars["Amp"].value, world.noise.pars["Seed"].value) == (INTRO + pasted, 0.3, 2.0)
    assert world.presets.current == "intro"
    world.history.undo()
    assert (world.map.rows, world.noise.pars["Amp"].value, world.noise.pars["Seed"].value) == (INTRO, 0.9, 5.0)
    world.history.redo()
    assert (world.map.rows, world.noise.pars["Amp"].value) == (INTRO + pasted, 0.3)


def test_a_paste_from_a_control_writes_the_values_of_the_rows_that_land_only(world: World) -> None:
    clipboard = Clipboard(world.map)
    world.noise.pars["Amp"].value = 0.3
    clipboard.copy(["k1", "k2"])
    world.noise.pars["Amp"].value, world.noise.pars["Seed"].value = 0.9, 5.0
    planned = clipboard.paste("k24")
    assert [row.control for row in planned.after[0]] == ["k1", "k2", "k24"]
    assert planned.values == ({"noise1:Amp": "0.9"}, {"noise1:Amp": "0.3"})
