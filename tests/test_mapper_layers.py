"""Mapper layers (`docs/layers.md`): the rows of one layer, merged back, the named layers, the live rows of a layer
and the holds of the session."""
from __future__ import annotations

from littlelib.midi.mapper.core.actions import actionLabel, layerName
from littlelib.midi.mapper.core.automap import Group
from littlelib.midi.mapper.core.layers import joined, layerNames, within
from littlelib.midi.mapper.core.pages import composed, pageNote
from littlelib.midi.mapper.core.params import ACTION
from littlelib.midi.mapper.core.rows import Row
from mapper_helpers import Host, binding, lcxl3

ROWS = [Row("k1", "a:X"), Row("b1", "layer.shift"), Row("k1", "a:Y", layer="shift"), Row("k2", "a:Z", 2, layer="fx")]


def test_a_layer_action_holds_the_layer_it_names() -> None:
    assert (layerName("layer.shift"), actionLabel("layer.shift")) == ("shift", "Hold shift")
    assert (layerName("page.next"), layerName("layer.x:Y")) == ("", "")


def test_an_edit_sees_the_rows_of_its_layer_without_the_layer_cell() -> None:
    assert within(ROWS, "") == ROWS[:2]
    assert within(ROWS, "shift") == [Row("k1", "a:Y")]


def test_edited_rows_replace_those_of_their_layer_only() -> None:
    edited = joined(ROWS, [Row("k3", "a:W")], "shift")
    assert edited == [*ROWS[:2], Row("k3", "a:W", layer="shift"), ROWS[3]]
    assert joined(ROWS, [Row("k4", "a:V")], "") == [Row("k4", "a:V"), *ROWS[2:]]
    assert joined(ROWS, [Row("k4", "a:V")], "new") == [*ROWS, Row("k4", "a:V", layer="new")]


def test_the_named_layers_come_from_the_profile_the_rows_and_the_pick() -> None:
    assert layerNames(lcxl3(), []) == ["solo", "mute", "shift"]
    assert layerNames([], ROWS) == ["shift", "fx"]
    assert layerNames([], ROWS, "fx") == ["shift", "fx"]
    assert layerNames([], [], "new") == ["new"]


def test_a_layer_row_replaces_the_base_binding_of_its_control_only() -> None:
    live = composed(ROWS, [], 1, "shift")
    assert [row for row, _ in live] == [ROWS[1], ROWS[2]]
    assert [row for row, _ in composed(ROWS, [], 1)] == ROWS[:2]
    assert [row for row, _ in composed(ROWS, [], 2, "fx")] == [ROWS[0], ROWS[1], ROWS[3]]


def test_a_page_row_of_a_layer_replaces_its_every_page_row() -> None:
    rows = [Row("k1", "a:X", layer="fx"), Row("k1", "a:Y", 2, layer="fx")]
    assert [row.target for row, _ in composed(rows, [], 1, "fx")] == ["a:X"]
    assert [row.target for row, _ in composed(rows, [], 2, "fx")] == ["a:Y"]


def test_the_auto_group_falls_through_to_a_layer() -> None:
    group = Group("a", "k1", 1, (Row("k1", "a:X", 1), Row("k2", "a:Y", 1)))
    live = composed([Row("k1", "b:X", layer="fx")], [group], 1, "fx")
    assert [(row.target, auto) for row, auto in live] == [("a:Y", True), ("b:X", False)]


def test_a_layer_counts_as_empty_without_a_parameter_binding() -> None:
    rows = [Row("b1", "layer.shift"), Row("k1", "a:X", 2), Row("b1", "page.first", layer="shift")]
    assert [pageNote(rows, [], 1, layer) for layer in ("", "shift")] == ["Empty", "Empty"]
    assert pageNote(rows, [], 2, "shift") == ""


def test_a_hold_lasts_while_its_button_is_pressed_and_runs_no_action() -> None:
    host = Host([binding("shift", "layer.shift", ACTION), binding("solo", "layer.solo", ACTION)])
    assert (host.drive("shift", 1.0), host.session.held) == ([], "shift")
    host.drive("solo", 1.0)
    assert host.session.held == "solo"
    host.drive("solo", 0.0)
    assert host.session.held == "shift"


def test_a_release_ends_the_hold_whatever_the_button_is_bound_to_now() -> None:
    host = Host([binding("shift", "layer.shift", ACTION)])
    host.send("shift", 1.0)
    host.session.bind([binding("shift", "page.first", ACTION)])
    assert (host.send("shift", 0.0), host.session.held) == ([], "")


def test_a_state_names_the_layer_of_its_binding() -> None:
    layered = binding()._replace(layer="shift")
    assert Host([layered], X=0.0).state("k1").layer == "shift"
