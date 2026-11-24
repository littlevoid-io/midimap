"""Mapper layers (`docs/layers.md`): the rows of one layer, merged back, the number of layers, the live rows of a
layer, and the layer shown: the current layer, holds, layer steps and picks on the panel."""
from __future__ import annotations

import pytest
from littlelib.midi.mapper.core.actions import actionLabel, heldLayer
from littlelib.midi.mapper.core.automap import Group
from littlelib.midi.mapper.core.layers import joined, layerCount, within
from littlelib.midi.mapper.core.pages import composed, pageNote
from littlelib.midi.mapper.core.params import ACTION
from littlelib.midi.mapper.core.rows import Row, parseMap, toCells
from mapper_helpers import Host, binding

ROWS = [Row("k1", "a:X"), Row("b1", "layer.2"), Row("k1", "a:Y", layer=2), Row("k2", "a:Z", 2, layer=3)]
# Shift Layer, an absolute hold and the layer steps, on a map of 3 layers.
LAYERED = [binding(control, target, ACTION) for control, target in (
    ("shift", "layer.shift"), ("solo", "layer.3"), ("trackleft", "layer.previous"), ("trackright", "layer.next"))]
# A layer event: (control, value) at the device, or a layer picked on the panel.
Event = tuple[str, float] | int


def test_a_hold_holds_the_layer_it_numbers_and_shift_layer_the_one_above() -> None:
    assert (heldLayer("layer.2"), actionLabel("layer.2")) == (2, "Hold layer 2")
    assert (heldLayer("layer.shift"), actionLabel("layer.shift")) == (0, "Shift Layer")
    assert [heldLayer(target) for target in ("layer.0", "layer.02", "layer.x", "layer.next", "page.next")] == [None] * 5
    assert (actionLabel("layer.previous"), actionLabel("layer.next")) == ("Previous layer", "Next layer")


def test_the_layer_cell_is_a_number_from_1_and_1_is_written_as_the_default() -> None:
    cells = toCells(ROWS)
    assert [(len(line), line[-1]) for line in cells[1:]] == [(2, "a:X"), (2, "layer.2"), (12, "2"), (12, "3")]
    assert parseMap(cells) == ROWS
    assert parseMap([["control", "target", "page", "mode", "min", "max", "curve", "label", "color", "group", "pin",
                      "layer"], ["k1", "a:X", *["-"] * 9, "1"]]) == [Row("k1", "a:X")]


def test_an_edit_sees_the_rows_of_its_layer_as_rows_of_layer_1() -> None:
    assert within(ROWS, 1) == ROWS[:2]
    assert within(ROWS, 2) == [Row("k1", "a:Y")]


def test_edited_rows_replace_those_of_their_layer_only() -> None:
    assert joined(ROWS, [Row("k3", "a:W")], 2) == [*ROWS[:2], Row("k3", "a:W", layer=2), ROWS[3]]
    assert joined(ROWS, [Row("k4", "a:V")], 1) == [Row("k4", "a:V"), *ROWS[2:]]
    assert joined(ROWS, [Row("k4", "a:V")], 4) == [*ROWS, Row("k4", "a:V", layer=4)]


def test_the_layer_count_is_the_highest_layer_a_row_is_on() -> None:
    assert (layerCount([]), layerCount(ROWS[:2]), layerCount(ROWS)) == (1, 1, 3)


def test_a_layer_row_replaces_the_base_binding_of_its_control_only() -> None:
    assert [row for row, _ in composed(ROWS, [], 1, 2)] == [ROWS[1], ROWS[2]]
    assert [row for row, _ in composed(ROWS, [], 1)] == ROWS[:2]
    assert [row for row, _ in composed(ROWS, [], 2, 3)] == [ROWS[0], ROWS[1], ROWS[3]]


def test_a_page_row_of_a_layer_replaces_its_every_page_row() -> None:
    rows = [Row("k1", "a:X", layer=2), Row("k1", "a:Y", 2, layer=2)]
    assert [row.target for row, _ in composed(rows, [], 1, 2)] == ["a:X"]
    assert [row.target for row, _ in composed(rows, [], 2, 2)] == ["a:Y"]


def test_the_auto_group_falls_through_to_a_layer() -> None:
    group = Group("a", "k1", 1, (Row("k1", "a:X", 1), Row("k2", "a:Y", 1)))
    live = composed([Row("k1", "b:X", layer=2)], [group], 1, 2)
    assert [(row.target, auto) for row, auto in live] == [("a:Y", True), ("b:X", False)]


def test_a_layer_counts_as_empty_without_a_parameter_binding() -> None:
    rows = [Row("b1", "layer.2"), Row("k1", "a:X", 2), Row("b1", "page.first", layer=2)]
    assert [pageNote(rows, [], 1, layer) for layer in (1, 2)] == ["Empty", "Empty"]
    assert pageNote(rows, [], 2, 2) == ""


def shown(events: list[Event], current: int = 1) -> list[int]:
    """The layer shown after each event, from `current` on a map of 3 layers."""
    host = Host(LAYERED)
    host.layer, host.layers = current, 3
    layers = []
    for event in events:
        if isinstance(event, int):
            host.pick(event)
        else:
            host.send(*event)
        layers.append(host.shown())
    return layers


SHIFT, RELEASE = ("shift", 1), ("shift", 0)
UP, DOWN = ("trackright", 1), ("trackleft", 1)
SOLO, SOLOED = ("solo", 1), ("solo", 0)


@pytest.mark.parametrize(("current", "events", "layers"), [
    (1, [SHIFT, RELEASE], [2, 1]),
    (2, [SHIFT, RELEASE], [3, 2]),
    (3, [SHIFT, RELEASE], [4, 3]),
    (4, [SHIFT], [4]),
    (3, [UP, UP, DOWN], [4, 4, 3]),
    (2, [DOWN, DOWN], [1, 1]),
    (1, [SHIFT, UP, RELEASE], [2, 3, 2]),
    (1, [SHIFT, DOWN, RELEASE], [2, 2, 1]),
    (3, [SHIFT, UP, RELEASE], [4, 4, 4]),
    (1, [SHIFT, SOLO, SOLOED, RELEASE], [2, 3, 2, 1]),
    (1, [SOLO, SHIFT, RELEASE, SOLOED], [3, 2, 3, 1]),
    (1, [SHIFT, 3, RELEASE], [2, 3, 3]),
    (1, [SHIFT, 1, SOLO, SOLOED], [2, 1, 3, 2]),
    (1, [SHIFT, 4, UP, RELEASE], [2, 4, 4, 4]),
    (1, [3, SHIFT], [3, 4]),
], ids=["shift from 1", "shift from 2", "shift from the last", "shift from the new layer", "step up to the end",
        "step down to 1", "step up while shifted, release", "step down while shifted at 1", "step up while shifted at the end",
        "hold within shift", "shift within hold", "pick during shift, release", "pick during shift, hold",
        "pick during shift, step", "shift after a pick"])
def test_the_layer_shown_follows_holds_steps_and_picks(current: int, events: list[Event], layers: list[int]) -> None:
    assert shown(events, current) == layers


def test_a_state_numbers_the_layer_of_its_binding() -> None:
    assert Host([binding()._replace(layer=2)], X=0.0).state("k1").layer == 2
