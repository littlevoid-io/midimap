"""Marks and the preset fields of `state` on stand-ins for the TD objects (`preset_world.py`): targets of every page,
a save that leaves the state unsent, the folder listed with each state, and the note at start."""
from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.core.rows import Row
from littlelib.midi.mapper.core.snapshot import snapshot
from littlelib.midi.mapper.panel.presets import stated
from preset_world import World, built

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.protocol import Snapshot
    from littlelib.midi.mapper.mapper import MapperExt

# `noise1:Amp` on page 1, `geo1:Tx` on page 2; page 1 is shown.
ROWS = [Row("k1", "noise1:Amp", 1), Row("k1", "geo1:Tx", 2), Row("b1", "preset.save")]


@pytest.fixture
def world(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> World:
    world = built(tmp_path, monkeypatch, ROWS)
    world.write("intro", ROWS, {"noise1:Amp": "0.5", "geo1:Tx": "0"})
    world.mapper.par.Preset.val = "intro"
    world.presets.start()
    return world


def state(world: World) -> Snapshot:
    """The `state` message the page gets."""
    return stated(cast("MapperExt", SimpleNamespace(Presets=world.presets)), snapshot([], 1, 2, [], "", "", "edit", True))


def test_a_target_on_another_page_makes_the_marks_stale_and_the_mapper_differ(world: World) -> None:
    marks = world.presets.marks
    assert (marks.stale(), marks.differs) == (False, False)
    world.geo.par.Tx.val = 0.4
    assert marks.stale()
    world.flush()
    assert (marks.stale(), marks.differs) == (False, True)
    world.mapper.par.Changemarks.val = 0
    assert marks.stale()


def test_a_save_from_the_device_leaves_the_state_unsent_when_only_the_map_differed(world: World) -> None:
    world.map.apply(([*ROWS, Row("k2", "noise1:Seed")], world.map.auto.save()))
    world.bind()
    world.flush()
    assert (state(world)["differs"], world.presets.unsent()) == (True, False)
    assert world.presets.act("preset.save") is None
    assert (world.presets.marks.differs, world.presets.unsent()) == (False, True)
    assert (state(world)["differs"], world.presets.unsent()) == (False, False)


def test_each_state_lists_the_folder_and_a_preset_needs_both_files(world: World) -> None:
    world.write("verse", ROWS, {})
    world.write("solo", None, {})
    assert state(world)["presets"] == ["intro", "verse"]
    assert world.presets.recall("solo") is None
    assert world.presets.note == "No preset solo"


def test_start_clears_the_note_before(world: World) -> None:
    world.presets.recall("missing")
    world.mapper.par.Presetfolder.val = "elsewhere"
    world.presets.start()
    assert (world.presets.note, world.presets.current, state(world)["presets"]) == ("", "", [])
