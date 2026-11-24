"""The preset folder on stand-ins for the TD objects (`preset_world.py`): file writes, new, save, rename, delete of
another preset and its undo, the project save and the rename pass."""
from __future__ import annotations

from pathlib import Path

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.comp.files import readText, writeText
from littlelib.midi.mapper.core.rows import Row
from preset_world import World, built

ROWS = [Row("k1", "noise1:Amp"), Row("k2", "noise1:Seed"), Row("b1", "preset.next")]
MAP = "control\ttarget\tpage\tmode\tmin\tmax\tcurve\tlabel\tcolor\tgroup\tpin\tlayer\nk1\tnoise1:Amp\nk2\tnoise1:Seed\nb1\tpreset.next\n"


@pytest.fixture
def world(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> World:
    return built(tmp_path, monkeypatch, ROWS)


def test_a_text_is_written_through_a_temporary_file_only_when_it_changed(tmp_path: Path) -> None:
    path = tmp_path / "a.tsv"
    assert readText(path) is None
    assert (writeText(path, "x\n"), writeText(path, "x\n"), readText(path)) == (True, False, "x\n")
    assert [file.name for file in tmp_path.iterdir()] == ["a.tsv"]


def test_new_saves_the_mapper_as_the_first_free_preset(world: World) -> None:
    """`preset01` has a values file only: no preset, but its name is taken and its file stays."""
    world.write("preset01", None, {})
    world.presets.create()
    assert (world.presets.current, world.mapper.par.Preset.val, world.presets.names) == ("preset02", "preset02",
                                                                                         ["preset02"])
    assert world.text("preset01.values.tsv") == "target\tvalue\n"
    assert world.text("preset02.map.tsv") == MAP
    assert world.text("preset02.values.tsv") == "target\tvalue\nnoise1:Amp\t0.5\nnoise1:Seed\t1\n"


def test_save_keeps_the_text_of_an_unchanged_value(world: World) -> None:
    world.write("intro", ROWS, {"noise1:Amp": "0.50", "noise1:Seed": "1.0"})
    world.mapper.par.Preset.val = "intro"
    world.presets.start()
    world.noise.par.Seed.val = 3.0
    world.presets.save()
    assert world.text("intro.values.tsv") == "target\tvalue\nnoise1:Amp\t0.50\nnoise1:Seed\t3\n"


def test_a_project_save_in_the_live_state_writes_its_files_and_creates_no_preset(world: World) -> None:
    world.presets.saveProject()
    assert (world.presets.current, world.mapper.par.Preset.val, world.presets.names) == ("", "", [])
    assert world.text("_live.map.tsv") == MAP
    assert world.text("_live.values.tsv") == "target\tvalue\nnoise1:Amp\t0.5\nnoise1:Seed\t1\n"


def test_a_project_save_writes_the_current_preset(world: World) -> None:
    world.write("intro", ROWS, {"noise1:Amp": "0.50"})
    world.mapper.par.Preset.val = "intro"
    world.presets.start()
    world.noise.par.Amp.val = 0.75
    world.presets.saveProject()
    assert (world.presets.current, world.presets.names) == ("intro", ["intro"])
    assert world.text("intro.values.tsv") == "target\tvalue\nnoise1:Amp\t0.75\nnoise1:Seed\t1\n"


def test_an_empty_preset_folder_is_the_project_folder(world: World, tmp_path: Path) -> None:
    world.mapper.par.Presetfolder.val = ""
    world.presets.saveProject()
    assert (world.folder.exists(), (tmp_path / "_live.map.tsv").read_text(encoding="utf-8")) == (False, MAP)


def test_rename_moves_both_files_and_refuses_a_taken_name(world: World) -> None:
    world.write("intro", ROWS, {})
    world.write("outro", ROWS, {})
    world.mapper.par.Preset.val = "intro"
    world.presets.start()
    world.presets.rename("Outro")
    assert (world.presets.current, world.presets.note) == ("intro", "A preset named Outro exists")
    world.presets.rename("verse")
    assert (world.presets.current, world.presets.names, world.mapper.par.Preset.val) == ("verse", ["outro", "verse"],
                                                                                          "verse")
    assert sorted(file.name for file in world.folder.iterdir())[-2:] == ["verse.map.tsv", "verse.values.tsv"]


def test_delete_of_another_preset_is_one_undo_step_that_writes_both_files_back(world: World) -> None:
    world.write("intro", ROWS, {"noise1:Amp": "0.25"})
    world.write("outro", ROWS, {})
    world.mapper.par.Preset.val = "outro"
    world.presets.start()
    world.undo.commit(world.presets.remove("intro"))
    assert (world.presets.current, world.presets.names, world.noise.par.Amp.val) == ("outro", ["outro"], 0.5)
    world.steps.undo()
    assert (world.presets.current, world.presets.names) == ("outro", ["intro", "outro"])
    assert world.text("intro.values.tsv") == "target\tvalue\nnoise1:Amp\t0.25\n"
    assert world.presets.remove("gone") is None


def test_undo_and_redo_of_such_a_delete_send_the_state_with_the_folder_changed(world: World) -> None:
    world.write("intro", ROWS, {})
    world.write("outro", ROWS, {})
    world.mapper.par.Preset.val = "outro"
    world.presets.start()
    world.undo.commit(world.presets.remove("intro"))
    world.presets.sent = world.presets.shown()
    world.steps.undo()
    world.presets.sent = world.presets.shown()
    world.steps.redo()
    assert world.sends == [True, True]
    assert world.presets.names == ["outro"]


def test_the_rename_pass_rewrites_every_preset_and_skips_a_collision(world: World) -> None:
    world.write("intro", ROWS, {"noise1:Amp": "0.25"})
    world.write("clash", [Row("k1", "noise1:Amp"), Row("k2", "noise2:Amp")], {})
    world.mapper.par.Preset.val = "intro"
    world.presets.start()
    world.noise.path = "/project/noise2"
    world.bind()
    assert world.map.rows[0] == Row("k1", "noise2:Amp")
    assert world.text("intro.values.tsv") == "target\tvalue\nnoise2:Amp\t0.25\n"
    assert world.text("intro.map.tsv") == MAP.replace("noise1", "noise2")
    assert "noise1:Amp" in world.text("clash.map.tsv")
    assert world.presets.note == "Renamed 2 targets in 1 presets; skipped clash"


def test_the_rename_pass_also_rewrites_the_live_state(world: World) -> None:
    world.presets.keepLive()
    world.noise.path = "/project/noise2"
    world.bind()
    assert world.text("_live.map.tsv") == MAP.replace("noise1", "noise2")
