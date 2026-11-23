"""The live state on stand-ins for the TD objects (`preset_world.py`): its files, written when the mapper leaves it;
its recall; delete back to it; duplicate; the `Preset` menu; the `Changemarks` toggle; and the state the page gets."""
from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.core.events import State
from littlelib.midi.mapper.core.lights import Light
from littlelib.midi.mapper.core.rows import Row
from littlelib.midi.mapper.core.snapshot import snapshot
from littlelib.midi.mapper.panel.presets import stated
from mapper_helpers import lcxl3
from preset_world import World, built

if TYPE_CHECKING:
    from littlelib.midi.mapper.mapper import MapperExt

ROWS = [Row("k1", "noise1:Amp"), Row("k2", "noise1:Seed")]
INTRO = [Row("k1", "noise1:Amp"), Row("k3", "geo1:Tx")]
FIRST = [State("k1", "Amp", "", 0.2, "ffffff", "", "noise1:Amp", light=Light("float"))]


@pytest.fixture
def world(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> World:
    world = built(tmp_path, monkeypatch, ROWS)
    world.write("intro", INTRO, {"noise1:Amp": "0.2", "geo1:Tx": "0.7"})
    return world


def shown(world: World) -> tuple[str, list[str], str]:
    """The current preset and the names of the `state` message, and the par `Preset`."""
    message = stated(cast("MapperExt", SimpleNamespace(Presets=world.presets)), snapshot([], 1, 1, [], "", "", "edit", True))
    return message["preset"], message["presets"], world.mapper.par.Preset.val


def amp(world: World) -> float:
    return world.noise.par.Amp.val


def test_leaving_the_live_state_writes_it_and_a_pick_of_live_recalls_it(world: World) -> None:
    world.noise.par.Amp.val = 0.9
    world.undo.commit(world.presets.recall("intro"))
    assert "noise1:Amp\t0.9\n" in world.text("_live.values.tsv")
    assert (world.map.rows, amp(world)) == (INTRO, 0.2)
    world.noise.par.Amp.val = 0.4
    world.undo.commit(world.presets.pick("_live"))
    assert (world.map.rows, amp(world), shown(world)) == (ROWS, 0.9, ("", ["intro"], ""))
    assert "noise1:Amp\t0.4" not in world.text("intro.values.tsv")
    world.steps.undo()
    assert (world.map.rows, amp(world), world.presets.current) == (INTRO, 0.4, "intro")


def test_the_live_state_has_no_marks_nothing_to_save_or_reset(world: World) -> None:
    world.noise.par.Amp.val = 0.9
    world.presets.marks.lit(FIRST)
    assert (world.presets.marks.differs, world.presets.reset(), world.presets.pick("")) == (False, None, None)
    world.presets.save()
    assert sorted(file.name for file in world.folder.iterdir()) == ["intro.map.tsv", "intro.values.tsv"]


def test_deleting_the_current_preset_returns_to_the_live_state_in_one_undo_step(world: World) -> None:
    world.undo.commit(world.presets.recall("intro"))
    world.noise.par.Amp.val = 0.6
    world.undo.commit(world.presets.remove("intro"))
    assert (world.map.rows, amp(world), shown(world)) == (ROWS, 0.5, ("", [], ""))
    assert not (world.folder / "intro.map.tsv").exists()
    world.steps.undo()
    assert (world.map.rows, amp(world), shown(world)) == (INTRO, 0.6, ("intro", ["intro"], "intro"))
    assert world.text("intro.values.tsv") == "target\tvalue\nnoise1:Amp\t0.2\ngeo1:Tx\t0.7\n"
    world.steps.redo()
    assert (world.map.rows, shown(world)) == (ROWS, ("", [], ""))


def test_duplicate_copies_a_preset_and_of_the_live_state_creates_one(world: World) -> None:
    world.presets.duplicate("intro")
    world.presets.duplicate("intro")
    assert (world.presets.current, world.presets.names) == ("", ["intro", "intro 02", "intro 03"])
    assert world.text("intro 02.map.tsv") == world.text("intro.map.tsv")
    world.noise.par.Amp.val = 0.3
    world.presets.duplicate("")
    assert shown(world) == ("preset01", ["intro", "intro 02", "intro 03", "preset01"], "preset01")
    assert "noise1:Amp\t0.3\n" in world.text("_live.values.tsv")


def test_the_preset_menu_starts_with_live_and_an_empty_pick_recalls_it(world: World) -> None:
    world.presets.start()
    assert (world.presets.menu.menuNames, world.presets.menu.menuLabels) == (["_live", "intro"], ["Live (no preset)", "intro"])
    world.undo.commit(world.presets.pick("intro"))
    planned = world.presets.pick("")
    assert planned is not None and planned.preset == ("intro", "")


def test_change_marks_off_hide_changed_and_differs_but_not_warnings(world: World) -> None:
    world.undo.commit(world.presets.recall("intro"))
    world.noise.par.Amp.val = 0.9
    world.presets.marks.recalled(["noise1:Amp"])
    world.noise.par.Amp.mode = 1
    world.mapper.par.Changemarks.val = 0
    cells = world.presets.marks.cells(lcxl3(), world.presets.marks.lit(FIRST))
    assert ([row[-2:] for row in cells if row[0] == "k1"], world.presets.marks.differs) == ([["", "driven"]], False)
    world.mapper.par.Changemarks.val = 1
    world.presets.marks.lit(FIRST)
    assert world.presets.marks.differs


def test_new_after_undo_to_the_live_state_is_current_and_shown(world: World) -> None:
    """Regression: undo back to the live state, then a new preset; it is current, in `Preset` and in the state with
    its name listed. A project save there writes the live state and creates no preset."""
    world.write("preset1", ROWS, {})
    world.write("preset2", ROWS, {})
    world.undo.commit(world.presets.recall("intro"))
    world.presets.create()
    world.steps.undo()
    assert shown(world) == ("", ["intro", "preset01", "preset1", "preset2"], "")
    world.presets.saveProject()
    assert (world.presets.names, (world.folder / "_live.map.tsv").exists()) == (["intro", "preset01", "preset1",
                                                                                 "preset2"], True)
    world.presets.create()
    assert shown(world) == ("preset02", ["intro", "preset01", "preset02", "preset1", "preset2"], "preset02")
