"""Mapper drivers (`lcxl3`, `generic`) and auto-map, against the shared vectors."""
from __future__ import annotations

from typing import Any

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.core.automap import (
    Group,
    cleared,
    gathered,
    lay,
    retargeted,
    settled,
)
from littlelib.midi.mapper.core.events import Input, State
from littlelib.midi.mapper.core.params import Param
from littlelib.midi.mapper.core.profile import Control, parseProfile
from littlelib.midi.mapper.core.rows import Row
from littlelib.midi.mapper.drivers import generic
from littlelib.midi.mapper.drivers import lcxl3 as xl3
from littlelib.midi.mapper.drivers.generic import Generic, Report, bySource
from littlelib.midi.mapper.drivers.settings import Settings
from mapper_helpers import lcxl3, vectors

BUILTIN = Generic(Settings())
CONTROLS = lcxl3()
SOURCES = bySource(CONTROLS)
SMALL = parseProfile([["control", "kind", "row", "col", "source", "index"],
                      ["k[1-2]", "encoder", "1", "[1-2]", "ch1ctrl[1-2]", "[1-2]"],
                      ["s1", "fader", "2", "1", "ch1ctrl3", "3"], ["b1", "button", "3", "1", "ch1ctrl4", "4"],
                      ["dark", "button", "3", "2", "ch10n37", "-"]])


def state(cells: list[Any] | None) -> State | None:
    return None if cells is None else State(*cells)


@pytest.mark.parametrize("case", vectors("lcxl3_decode"))
def test_lcxl3_decodes_input_and_reports(case: dict[str, Any]) -> None:
    expected = Input(*case["input"]) if "input" in case else Report(*case["report"]) if "report" in case else None
    assert xl3.decode(SOURCES, tuple(case["bytes"])) == expected


@pytest.mark.parametrize("case", vectors("lcxl3_feedback"))
def test_lcxl3_sends_only_changed_feedback(case: dict[str, Any]) -> None:
    current = State(*case["state"])
    before = state(case["previous"])
    previous = {before.control: before} if before else {}
    assert xl3.feedback(CONTROLS, previous, [current]) == [tuple(message) for message in case["messages"]]


def test_lcxl3_start_enables_daw_mode_and_displays() -> None:
    messages = xl3.start(CONTROLS)
    assert messages[:6] == [(0x9F, 0x0C, 0x00), (0x9F, 0x0C, 0x7F), (0xB6, 69, 0), (0xB6, 72, 0), (0xB6, 73, 0),
                            (0xF0, 0x00, 0x20, 0x29, 0x02, 0x15, 0x04, 13, 0x61, 0xF7)]
    assert len(messages) == 5 + 24 + 8
    assert xl3.start(CONTROLS, relative=True)[2:5] == [(0xB6, 69, 127), (0xB6, 72, 127), (0xB6, 73, 127)]
    assert BUILTIN.start(SMALL) == BUILTIN.stop() == BUILTIN.title("a", "b", "c") == []
    assert xl3.stop() == [(0x9F, 0x0C, 0x00)]


def test_lcxl3_sets_encoder_positions_and_the_title() -> None:
    byName = {control.name: control for control in CONTROLS}
    assert xl3.position(byName["k1"], 0.5) == [(0xBF, 13, 64)]
    assert xl3.position(byName["shift"], 0.5) == []
    messages = xl3.title("mapper", "Page 1 / 2", "café")
    assert messages[0] == (0xF0, 0x00, 0x20, 0x29, 0x02, 0x15, 0x04, 0x35, 0x02, 0xF7)
    assert messages[3] == (0xF0, 0x00, 0x20, 0x29, 0x02, 0x15, 0x06, 0x35, 2, *b"caf?", 0xF7)
    assert messages[-1] == (0xF0, 0x00, 0x20, 0x29, 0x02, 0x15, 0x04, 0x35, 0x7F, 0xF7)


def test_generic_decodes_controllers_and_notes() -> None:
    sources = bySource(SMALL)
    assert generic.decode(sources, (0xB0, 1, 127)) == Input("k1", 1.0)
    assert generic.decode(sources, (0x99, 37, 90)) == Input("dark", 1.0)
    assert generic.decode(sources, (0x89, 37, 64)) == Input("dark", 0.0)
    assert generic.decode(sources, (0xB0, 9, 127)) is None
    assert generic.decode(sources, (0xF0, 0x7E, 0x7F, 0x06, 0x01, 0xF7)) is None
    assert BUILTIN.feedback(SMALL, {}, [State("k1", "X", "1", 1.0, "ffffff", "")], xl3.FLOORS) == []
    assert BUILTIN.decode(sources, (0xB0, 1, 65)) == Input("k1", 65 / 127)


@pytest.mark.parametrize("case", vectors("automap"))
def test_automap_fills_free_controls(case: dict[str, Any]) -> None:
    params = [Param(target, target, style) for target, style in case["params"]]
    manual = [Row(*cells) for cells in case["manual"]]
    before = tuple(Row(*cells) for cells in case.get("before", []))
    group = Group("g", case.get("start", ""), case.get("page", 1), before, frozenset(case.get("cleared", [])))
    laid = lay(group, params, CONTROLS, manual, case.get("compact", False))
    assert list(laid.rows) == [Row(*cells) for cells in case["rows"]]


def test_automap_overflows_to_faders_then_pages() -> None:
    params = [Param(f"a:P{i}", f"P{i}", "float") for i in range(1, 6)] + [Param("a:On", "On", "toggle")]
    rows = lay(Group("g"), params, SMALL, [Row("k2", "b:W", 1)]).rows
    assert list(rows) == [Row("k1", "a:P1", 1), Row("s1", "a:P2", 1), Row("k1", "a:P3", 2), Row("k2", "a:P4", 2),
                    Row("s1", "a:P5", 2), Row("b1", "a:On", 1)]


def test_automap_stops_without_free_controls() -> None:
    controls: list[Control] = [control for control in SMALL if control.kind == "button"]
    assert lay(Group("g"), [Param("a:X", "X", "float")], controls, []).rows == ()
    assert lay(Group("g"), [Param("a:On", "On", "toggle")], controls, [Row("b1", "page.next")]).rows == ()


def test_an_operator_dropped_on_the_map_is_a_group_and_moves_the_rows_it_has() -> None:
    params = [Param("a:X", "X", "float"), Param("a:Y", "Y", "float"), Param("a:Z", "Z", "float")]
    manual = [Row("k9", "b:W"), Row("k4", "a:Y", 1, curve="Cubic.In"), Row("k2", "a:Z", 1), Row("k10", "a:Z", 1)]
    rows = settled(manual, Group("a", "k9", 2), params, CONTROLS)
    assert rows == [Row("k9", "b:W"), Row("k10", "a:X", 2, group="a"), Row("k11", "a:Y", 2, curve="Cubic.In", group="a"),
                    Row("k12", "a:Z", 2, group="a")]


def test_a_group_of_the_map_moves_in_the_order_of_its_parameters() -> None:
    manual = [Row("k1", "b:W", 1), Row("k2", "a:Y", 1, group="a"), Row("k3", "a:X", 1, label="Size", group="a"),
              Row("k5", "a:Gone", 1, group="a"), Row("b1", "a:On", 1, group="a")]
    params = [Param("a:X", "X", "float"), Param("a:Y", "Y", "float"), Param("a:On", "On", "toggle")]
    rows = settled(manual, Group("a", "k1", 1), params, CONTROLS)
    assert rows == [Row("k1", "b:W", 1), Row("k5", "a:Gone", 1, group="a"), Row("k2", "a:X", 1, label="Size", group="a"),
                    Row("k3", "a:Y", 1, group="a"), Row("b1", "a:On", 1, group="a")]
    assert settled(manual, Group("a", "k7", 2), params, CONTROLS)[2:] == [
        Row("k7", "a:X", 2, label="Size", group="a"), Row("k8", "a:Y", 2, group="a"), Row("b1", "a:On", 2, group="a")]


def test_a_sorted_group_is_back_in_parameter_order_where_it_is() -> None:
    manual = [Row("k9", "b:W", 2), Row("k10", "a:Y", 2, group="a"), Row("k8", "a:X", 2, label="Size", group="a"),
              Row("k20", "a:Z", 2, group="a"), Row("b3", "a:On", 2, group="a"), Row("b1", "c:Go", 2)]
    params = [Param("a:X", "X", "float"), Param("a:Y", "Y", "float"), Param("a:Z", "Z", "float"),
              Param("a:On", "On", "toggle")]
    assert gathered(manual, "a", params, CONTROLS, 1) == [
        Row("k9", "b:W", 2), Row("b1", "c:Go", 2), Row("k8", "a:X", 2, label="Size", group="a"),
        Row("k10", "a:Y", 2, group="a"), Row("k11", "a:Z", 2, group="a"), Row("b3", "a:On", 2, group="a")]


def test_a_sorted_group_takes_the_page_for_rows_without_one() -> None:
    manual = [Row("k2", "a:Y", group="a"), Row("k1", "a:X", group="a")]
    params = [Param("a:X", "X", "float"), Param("a:Y", "Y", "float"), Param("a:On", "On", "toggle")]
    assert gathered(manual, "a", params, CONTROLS, 3) == [
        Row("k1", "a:X", 3, group="a"), Row("k2", "a:Y", 3, group="a"), Row("b1", "a:On", 3, group="a")]


def test_automap_groups_follow_renames_and_remember_cleared_targets() -> None:
    group = Group("g", rows=(Row("k1", "a:X", 1), Row("k2", "a:Y", 1)))
    emptied = cleared(group, "k1", 1)
    assert (emptied.rows, emptied.cleared) == ((Row("k2", "a:Y", 1),), frozenset({"a:X"}))
    assert cleared(group, "k1", 2) == group
    moved = retargeted(emptied, {"a:X": "c:X", "a:Y": "c:Y"})
    assert (moved.rows, moved.cleared) == ((Row("k2", "c:Y", 1),), frozenset({"c:X"}))
