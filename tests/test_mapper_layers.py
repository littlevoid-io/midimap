"""Mapper layers (`docs/layers.md`): the rows of one layer, merged back, the number of layers, the live rows of a
layer, holds, and presses held across a layer change or a page turn."""
from __future__ import annotations

import pytest
from littlelib.midi.mapper.comp.writes import applied
from littlelib.midi.mapper.core.actions import actionLabel, layerNumber
from littlelib.midi.mapper.core.automap import Group
from littlelib.midi.mapper.core.events import Write
from littlelib.midi.mapper.core.layers import joined, layerCount, within
from littlelib.midi.mapper.core.pages import composed, pageNote
from littlelib.midi.mapper.core.params import ACTION, Binding
from littlelib.midi.mapper.core.rows import Row, parseMap, toCells
from mapper_helpers import Host, binding

ROWS = [Row("k1", "a:X"), Row("b1", "layer.2"), Row("k1", "a:Y", layer=2), Row("k2", "a:Z", 2, layer=3)]
FIRE = binding("b1", "a:Fire", "pulse", stepped=True)
OTHER = binding("b1", "a:Other", "pulse", stepped=True)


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


def test_holds_end_with_their_own_release_in_any_order() -> None:
    host = Host([binding("shift", "layer.2", ACTION), binding("solo", "layer.3", ACTION)])
    assert (host.drive("shift", 1.0), host.session.held) == ([], 2)
    host.drive("solo", 1.0)
    held = [host.session.held]
    host.drive("shift", 0.0)
    held.append(host.session.held)
    host.drive("solo", 0.0)
    assert [*held, host.session.held] == [3, 3, 0]


def test_a_release_ends_the_hold_whatever_the_button_is_bound_to_now() -> None:
    host = Host([binding("shift", "layer.2", ACTION)])
    host.send("shift", 1.0)
    host.session.bind([binding("shift", "page.first", ACTION)])
    assert (host.send("shift", 0.0), host.session.held) == ([], 0)


@pytest.mark.parametrize("rebinds", [
    [[OTHER._replace(layer=2)]],
    [[OTHER]],
    [[OTHER], [OTHER._replace(layer=2)]],
    [[FIRE]],
    [[]],
], ids=["layer change", "page turn", "page turn and layer change", "falls through", "target removed"])
def test_a_momentary_press_is_released_on_the_binding_it_was_pressed_on(rebinds: list[list[Binding]]) -> None:
    host = Host([FIRE], Fire=0.0, Other=0.0)
    assert host.send("b1", 1.0) == [Write("a:Fire", 1.0)]
    for bindings in rebinds:
        host.session.bind(bindings)
    assert (host.send("b1", 0.0), host.values["a:Other"]) == ([Write("a:Fire", 0.0)], 0.0)


def test_the_release_of_a_target_removed_from_the_map_is_skipped() -> None:
    """The session still releases the removed target; the mapper has no par for it and skips the write."""
    assert applied([Write("a:Fire", 0.0)], {}, lambda name: None) == ["a:Fire"]


def test_the_new_binding_acts_from_its_first_press() -> None:
    host = Host([FIRE], Fire=0.0, Other=0.0)
    host.drive("b1", 1.0)
    host.session.bind([OTHER])
    host.drive("b1", 0.0)
    assert host.drive("b1", 1.0) == [Write("a:Other", 1.0)]


def test_a_release_without_a_press_writes_nothing() -> None:
    assert Host([FIRE], Fire=1.0).send("b1", 0.0) == []


def test_a_toggle_acts_on_its_press_only() -> None:
    toggle = binding("b2", "a:On", "toggle", stepped=True)
    host = Host([toggle], On=0.0, Off=0.0)
    assert host.send("b2", 1.0) == [Write("a:On", 1.0)]
    host.session.bind([toggle._replace(target="a:Off", layer=2)])
    assert (host.send("b2", 0.0), host.values) == ([], {"a:On": 1.0, "a:Off": 0.0})


def test_a_state_numbers_the_layer_of_its_binding() -> None:
    assert Host([binding()._replace(layer=2)], X=0.0).state("k1").layer == 2
