"""Shift Layer and Shift bindings (`docs/layers.md`): the `shift` layer cell, the live rows while shifted, the current
and the shown layer of the mapper, layer steps without an undo step, and copy and paste on a layer."""
from __future__ import annotations

from pathlib import Path

import pytest
from littlelib.midi.mapper.comp.clipboard import EMPTY, Clipboard
from littlelib.midi.mapper.comp.pages import Pages
from littlelib.midi.mapper.comp.writes import acted
from littlelib.midi.mapper.core.actions import SHIFTED
from littlelib.midi.mapper.core.layers import layerCount
from littlelib.midi.mapper.core.pages import composed
from littlelib.midi.mapper.core.params import ACTION
from littlelib.midi.mapper.core.rows import Row, parseMap, toCells
from mapper_helpers import Host, binding, lcxl3
from preset_world import World, built

BASE, SHIFTS = Row("pageup", "page.previous"), Row("pageup", "page.first", layer=SHIFTED)
STEP, OWN = Row("trackleft", "layer.previous", layer=SHIFTED), Row("pageup", "a:X", layer=2)
AMP, SEED = Row("k1", "noise1:Amp"), Row("k1", "noise1:Seed", layer=2)


def test_a_shift_binding_is_written_shift_in_the_layer_cell_and_makes_no_layer() -> None:
    cells = toCells([BASE, SHIFTS])
    assert (cells[2][-1], parseMap(cells), layerCount([BASE, SHIFTS])) == ("shift", [BASE, SHIFTS], 1)


@pytest.mark.parametrize(("layer", "shifted", "targets"), [
    (2, True, {"trackleft": "layer.previous", "pageup": "a:X"}),
    (3, True, {"pageup": "page.first", "trackleft": "layer.previous"}),
    (2, False, {"pageup": "a:X"}),
    (3, False, {"pageup": "page.previous"}),
], ids=["own row over shift binding", "shift binding over base", "own row", "base"])
def test_a_layer_row_wins_over_a_shift_binding_which_wins_over_the_base(layer: int, shifted: bool,
                                                                        targets: dict[str, str]) -> None:
    live = composed([BASE, SHIFTS, STEP, OWN], [], 1, layer, shifted)
    assert {row.control: row.target for row, _ in live} == targets


def test_a_release_ends_the_hold_whatever_the_button_is_bound_to_now() -> None:
    host = Host([binding("shift", "layer.shift", ACTION)])
    host.send("shift", 1.0)
    host.session.bind([binding("shift", "page.first", ACTION)])
    assert (host.send("shift", 0.0), host.shown()) == ([], 1)


@pytest.fixture
def world(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> World:
    world = built(tmp_path, monkeypatch, [AMP, SEED, BASE, SHIFTS])
    world.map.controls = lcxl3()
    return world


def test_shift_layer_shows_the_layer_above_the_current_one_until_a_pick(world: World) -> None:
    world.holds.hold("shift", SHIFTED)
    assert (world.map.current(), world.map.layer(), world.map.shifted()) == (1, 2, True)
    assert world.map.rows == [SEED._replace(layer=1)]
    world.map.pick(1)
    assert (world.map.layer(), world.map.shifted()) == (1, False)
    world.holds.release("shift")
    assert (world.map.layer(), world.mapper.par.Layer.val) == (1, 1)


def test_a_layer_step_moves_the_current_layer_without_an_undo_step(world: World) -> None:
    pages = Pages(world.map)
    assert {acted("layer.next", pages, world.presets, world.map) for _ in range(3)} == {None}
    assert (world.mapper.par.Layer.val, world.steps.callbacks) == (3, [])
    for _ in range(3):
        acted("layer.previous", pages, world.presets, world.map)
    assert world.mapper.par.Layer.val == 1


def test_a_copy_takes_the_rows_of_the_layer_shown_and_a_paste_writes_on_the_layer_shown(world: World) -> None:
    clipboard = Clipboard(world.map)
    world.map.pick(2)
    clipboard.copy(["pageup"])
    assert clipboard.paste("").note == EMPTY
    clipboard.copy(["k1"])
    world.map.pick(3)
    world.undo.commit(clipboard.paste("k2"))
    assert world.map.all == [SHIFTS, AMP, BASE, SEED, Row("k2", "noise1:Seed", 1, layer=3)]
