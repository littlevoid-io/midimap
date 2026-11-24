"""Mapper layers (`docs/layers.md`): the rows of one layer, merged back, the number of layers, the live rows of a
layer, and the layer shown by the last layer event."""
from __future__ import annotations

from pathlib import Path

import pytest
from littlelib.midi.mapper.core.actions import actionLabel, layerNumber
from littlelib.midi.mapper.core.automap import Group
from littlelib.midi.mapper.core.events import Shown
from littlelib.midi.mapper.core.layers import joined, layerCount, within
from littlelib.midi.mapper.core.pages import composed, pageNote
from littlelib.midi.mapper.core.params import ACTION
from littlelib.midi.mapper.core.rows import Row, parseMap, toCells
from mapper_helpers import Host, binding
from preset_world import built

ROWS = [Row("k1", "a:X"), Row("b1", "layer.2"), Row("k1", "a:Y", layer=2), Row("k2", "a:Z", 2, layer=3)]
HOLDS = [binding("shift", "layer.2", ACTION), binding("solo", "layer.3", ACTION)]
# A layer event: (control, value) at the device, or a layer picked on the panel.
Event = tuple[str, float] | int


def test_a_layer_action_holds_the_layer_it_numbers() -> None:
    assert (layerNumber("layer.2"), actionLabel("layer.2")) == (2, "Hold layer 2")
    assert [layerNumber(target) for target in ("layer.0", "layer.02", "layer.x", "page.next")] == [0, 0, 0, 0]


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


def shown(events: list[Event]) -> list[int]:
    """The layer shown after each event."""
    host = Host(HOLDS)
    layers = []
    for event in events:
        if isinstance(event, int):
            host.layer = event
        else:
            host.send(*event)
        layers.append(host.layer)
    return layers


@pytest.mark.parametrize(("events", "layers"), [
    ([("shift", 1), 1], [2, 1]),
    ([("shift", 1), 3], [2, 3]),
    ([("shift", 1), 3, ("shift", 0)], [2, 3, 1]),
    ([3, ("shift", 1)], [3, 2]),
    ([("shift", 1), 1, ("solo", 1), ("solo", 0), ("shift", 0)], [2, 1, 3, 2, 1]),
    ([("shift", 1), ("solo", 1), 1, ("shift", 0), ("solo", 0)], [2, 3, 1, 3, 1]),
], ids=["pick during a hold", "new layer during a hold", "release after a pick", "press after a pick",
        "two holds with a pick between", "pick between two presses"])
def test_the_last_layer_event_sets_the_layer_shown(events: list[Event], layers: list[int]) -> None:
    assert shown(events) == layers


def test_a_release_shows_a_layer_whatever_the_button_is_bound_to_now() -> None:
    host = Host(HOLDS[:1])
    host.send("shift", 1.0)
    host.session.bind([binding("shift", "page.first", ACTION)])
    assert host.send("shift", 0.0) == [Shown(1)]


def test_a_layer_shown_sets_layer_without_an_undo_step(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    world = built(tmp_path, monkeypatch, ROWS)
    assert world.apply([Shown(5)]) == []
    assert (world.map.layer(), world.mapper.par.Layer.val, world.steps.callbacks) == (5, 5, [])
    world.mapper.par.Layer.val = 0
    assert world.map.layer() == 1


def test_a_state_numbers_the_layer_of_its_binding() -> None:
    assert Host([binding()._replace(layer=2)], X=0.0).state("k1").layer == 2
