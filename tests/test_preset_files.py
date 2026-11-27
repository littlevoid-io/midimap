"""The preset folder on the ports in memory (`preset_world.py`): file writes, new, save, rename, delete of
another preset and its undo, the project save, the rename pass and file errors."""
from __future__ import annotations

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.core.rows import Row

from .preset_world import World

ROWS = [Row("k1", "noise1:Amp"), Row("k2", "noise1:Seed"), Row("b1", "preset.next")]
MAP = "control\ttarget\tpage\tmode\tmin\tmax\tcurve\tlabel\tcolor\tgroup\tpin\tlayer\nk1\tnoise1:Amp\nk2\tnoise1:Seed\nb1\tpreset.next\n"


@pytest.fixture
def world() -> World:
    return World(ROWS)


def refuse(*arguments: object) -> None:
    raise OSError("disk full")


def test_a_file_error_goes_to_the_note_and_the_current_preset_stays(world: World,
                                                                     monkeypatch: pytest.MonkeyPatch) -> None:
    world.write("intro", ROWS, {})
    world.store.preset = "intro"
    world.presets.start()
    for method in ("write", "move", "remove"):
        monkeypatch.setattr(world.files, method, refuse)
    world.presets.save()
    assert world.presets.note == "Preset intro not saved: disk full"
    world.presets.rename("verse")
    assert (world.presets.current, world.presets.note) == ("intro", "Preset intro not renamed: disk full")
    world.presets.create()
    assert (world.presets.current, world.presets.note) == ("intro", "Preset preset01 not saved: disk full")
    world.presets.duplicate("intro")
    assert (world.presets.names, world.presets.note) == (["intro"], "Preset intro not copied: disk full")


def test_a_delete_that_fails_keeps_the_preset_and_a_recall_that_cannot_read_is_refused(
        world: World, monkeypatch: pytest.MonkeyPatch) -> None:
    world.write("intro", ROWS, {})
    world.write("outro", ROWS, {})
    monkeypatch.setattr(world.files, "remove", refuse)
    world.undo.commit(world.presets.remove("intro"))
    assert (world.presets.names, world.presets.note) == (["intro", "outro"], "Preset intro not deleted: disk full")
    monkeypatch.setattr(world.files, "read", refuse)
    assert world.presets.recall("outro") is None
    assert (world.presets.current, world.presets.note) == ("", "Preset outro: disk full")


def test_new_saves_the_mapper_as_the_first_free_preset(world: World) -> None:
    """`preset01` has a values file only: no preset, but its name is taken and its file stays."""
    world.write("preset01", None, {})
    world.presets.create()
    assert (world.presets.current, world.store.preset, world.presets.names) == ("preset02", "preset02",
                                                                                         ["preset02"])
    assert world.text("preset01.values.tsv") == "target\tvalue\n"
    assert world.text("preset02.map.tsv") == MAP
    assert world.text("preset02.values.tsv") == "target\tvalue\nnoise1:Amp\t0.5\nnoise1:Seed\t1\n"


def test_save_keeps_the_text_of_an_unchanged_value(world: World) -> None:
    world.write("intro", ROWS, {"noise1:Amp": "0.50", "noise1:Seed": "1.0"})
    world.store.preset = "intro"
    world.presets.start()
    world.noise.pars["Seed"].value = 3.0
    world.presets.save()
    assert world.text("intro.values.tsv") == "target\tvalue\nnoise1:Amp\t0.50\nnoise1:Seed\t3\n"


def test_a_project_save_in_the_live_state_writes_its_files_and_creates_no_preset(world: World) -> None:
    world.presets.saveProject()
    assert (world.presets.current, world.store.preset, world.presets.names) == ("", "", [])
    assert world.text("_live.map.tsv") == MAP
    assert world.text("_live.values.tsv") == "target\tvalue\nnoise1:Amp\t0.5\nnoise1:Seed\t1\n"


def test_a_project_save_writes_the_current_preset(world: World) -> None:
    world.write("intro", ROWS, {"noise1:Amp": "0.50"})
    world.store.preset = "intro"
    world.presets.start()
    world.noise.pars["Amp"].value = 0.75
    world.presets.saveProject()
    assert (world.presets.current, world.presets.names) == ("intro", ["intro"])
    assert world.text("intro.values.tsv") == "target\tvalue\nnoise1:Amp\t0.75\nnoise1:Seed\t1\n"


def test_rename_moves_both_files_and_refuses_a_taken_name(world: World) -> None:
    world.write("intro", ROWS, {})
    world.write("outro", ROWS, {})
    world.store.preset = "intro"
    world.presets.start()
    world.presets.rename("Outro")
    assert (world.presets.current, world.presets.note) == ("intro", "A preset named Outro exists")
    world.presets.rename("verse")
    assert (world.presets.current, world.presets.names, world.store.preset) == ("verse", ["outro", "verse"],
                                                                                          "verse")
    assert world.listed()[-2:] == ["verse.map.tsv", "verse.values.tsv"]


def test_delete_of_another_preset_is_one_undo_step_that_writes_both_files_back(world: World) -> None:
    world.write("intro", ROWS, {"noise1:Amp": "0.25"})
    world.write("outro", ROWS, {})
    world.store.preset = "outro"
    world.presets.start()
    world.undo.commit(world.presets.remove("intro"))
    assert (world.presets.current, world.presets.names, world.noise.pars["Amp"].value) == ("outro", ["outro"], 0.5)
    world.history.undo()
    assert (world.presets.current, world.presets.names) == ("outro", ["intro", "outro"])
    assert world.text("intro.values.tsv") == "target\tvalue\nnoise1:Amp\t0.25\n"
    assert world.presets.remove("gone") is None


def test_undo_and_redo_of_such_a_delete_send_the_state_with_the_folder_changed(world: World) -> None:
    world.write("intro", ROWS, {})
    world.write("outro", ROWS, {})
    world.store.preset = "outro"
    world.presets.start()
    world.undo.commit(world.presets.remove("intro"))
    world.surface.end()
    world.surface.messages.clear()
    world.history.undo()
    world.surface.end()
    world.history.redo()
    world.surface.end()
    assert [message["type"] for message in world.surface.messages] == ["state", "state"]
    assert world.presets.names == ["outro"]


def test_the_rename_pass_rewrites_every_preset_and_skips_a_collision(world: World) -> None:
    world.write("intro", ROWS, {"noise1:Amp": "0.25"})
    world.write("clash", [Row("k1", "noise1:Amp"), Row("k2", "noise2:Amp")], {})
    world.store.preset = "intro"
    world.presets.start()
    world.noise.path = "noise2"
    world.bind()
    assert world.map.rows[0] == Row("k1", "noise2:Amp")
    assert world.text("intro.values.tsv") == "target\tvalue\nnoise2:Amp\t0.25\n"
    assert world.text("intro.map.tsv") == MAP.replace("noise1", "noise2")
    assert "noise1:Amp" in world.text("clash.map.tsv")
    assert world.presets.note == "Renamed 2 targets in 1 presets; skipped clash"


def test_the_rename_pass_also_rewrites_the_live_state(world: World) -> None:
    world.presets.keepLive()
    world.noise.path = "noise2"
    world.bind()
    assert world.text("_live.map.tsv") == MAP.replace("noise1", "noise2")
