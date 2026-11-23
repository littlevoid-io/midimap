"""Mapper map edits and the state snapshot. The vectors (`midi/mapper/spec/vectors.json`) are shared with the web
port."""
from __future__ import annotations

import json
from typing import Any

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.core.colors import (
    PALETTE,
    SPREAD,
    fresh,
    loosened,
    neighbors,
    tinted,
)
from littlelib.midi.mapper.core.edit import (
    assign,
    clear,
    colored,
    curved,
    grouped,
    live,
    packed,
    remapped,
    shifted,
    span,
    unused,
)
from littlelib.midi.mapper.core.rows import Row
from littlelib.midi.mapper.core.snapshot import snapshot
from mapper_helpers import MAPPER, lcxl3, vectors

CONTROLS = lcxl3()


@pytest.mark.parametrize("case", vectors("edits"))
def test_edits_rewrite_the_rows(case: dict[str, Any]) -> None:
    rows = [Row(*cells) for cells in case["rows"]]
    if "assign" in case:
        edit = case["assign"]
        edited = assign(rows, CONTROLS, edit["control"], edit["targets"], edit["page"])
    elif "color" in case:
        edit = case["color"]
        edited = colored(rows, live(rows, edit["control"], edit["page"]), edit["color"])
    elif "curve" in case:
        edit = case["curve"]
        edited = curved(rows, live(rows, edit["control"], edit["page"]), edit["curve"])
    else:
        edited = clear(rows, case["clear"]["control"], case["clear"]["page"])
    assert edited == [Row(*cells) for cells in case["result"]]


def test_a_color_is_rrggbb_or_empty() -> None:
    rows = [Row("k1", "a:X")]
    with pytest.raises(ValueError, match="rrggbb"):
        colored(rows, rows, "#ff8000")


def test_a_curve_is_a_name_of_the_easings() -> None:
    rows = [Row("k1", "a:X")]
    with pytest.raises(ValueError, match="Cubic"):
        curved(rows, rows, "Cubic")


@pytest.mark.parametrize("case", vectors("shifts"))
def test_an_insert_shifts_the_bindings_in_the_way(case: dict[str, Any]) -> None:
    assert shifted(CONTROLS, set(case["bound"]), case["start"], case["count"]) == case["moves"]


def test_a_remap_moves_the_live_rows_of_the_page_at_once() -> None:
    rows = [Row("k1", "a:X"), Row("k2", "a:Y", 2), Row("k2", "a:Z"), Row("k3", "a:W", 1)]
    assert remapped(rows, {"k1": "k2", "k2": "k1", "k3": "k4"}, 2) == [
        Row("k2", "a:X"), Row("k1", "a:Y", 2), Row("k2", "a:Z"), Row("k3", "a:W", 1)]


def test_span_stays_on_the_kind_of_its_first_control() -> None:
    assert span(CONTROLS, "k23", 4) == ["k23", "k24"]
    assert span(CONTROLS, "s7", 2) == ["s7", "s8"]
    assert span(CONTROLS, "b16", 3) == ["b16", "solo", "mute"]
    assert span(CONTROLS, "ghost", 2) == []


@pytest.mark.parametrize("case", vectors("snapshot"))
def test_snapshot_types_the_state_cells(case: dict[str, Any]) -> None:
    assert snapshot(case["cells"], **case["info"]) == case["message"]


def test_the_palette_is_the_one_of_the_spec() -> None:
    assert list(PALETTE) == json.loads((MAPPER / "spec" / "palette.json").read_text(encoding="utf-8"))
    assert sorted(SPREAD) == sorted(PALETTE)


def test_neighbors_are_one_step_away_in_the_layout() -> None:
    assert neighbors(CONTROLS, {"k10"}) == {"k2", "k9", "k11", "k18"}
    assert neighbors(CONTROLS, {"k1", "k2"}) == {"k3", "k9", "k10"}


def test_a_fresh_color_is_the_one_used_least_and_not_next_to_its_controls() -> None:
    first, second, third = SPREAD[:3]
    assert fresh([], CONTROLS, {"k1"}, 1) == first
    assert fresh([Row("k1", "a:X", 1, color=first)], CONTROLS, {"k20"}, 1) == second
    used = [Row(f"k{index + 1}", f"a:P{index}", 2, color=color) for index, color in enumerate(SPREAD) if color != third]
    assert fresh(used, CONTROLS, {"b1"}, 1) == third
    crowded = [*used, Row("k10", "a:Q", 1, color=third), Row("k20", "a:R", 1, color=third)]
    assert fresh(crowded, CONTROLS, {"k24"}, 1) == first
    assert fresh(crowded, CONTROLS, {"k2"}, 1) == first
    assert fresh([Row("k2", "a:X", 1, color=first)], CONTROLS, {"k1"}, 2) == second


def test_new_rows_share_the_color_one_of_them_has_or_a_fresh_one() -> None:
    rows = [Row("k1", "a:X", 1, color="ff8000"), Row("k2", "b:X", 1, group="b"), Row("k3", "b:Y", 1, group="b")]
    first = SPREAD[0]
    assert tinted(rows, rows[1:], CONTROLS, 1) == [rows[0], rows[1]._replace(color=first), rows[2]._replace(color=first)]
    held = [rows[0], rows[1]._replace(color="00ff00"), rows[2]]
    assert tinted(held, held[1:], CONTROLS, 1)[2].color == "00ff00"


def test_rows_that_leave_a_group_get_colors_of_their_own() -> None:
    red = "ff0000"
    rows = [Row(control, f"a:{control}", 1, color=red, group="a") for control in ("k3", "k1", "k2")] + [Row("k9", "b:X", 1)]
    ended = loosened(rows, rows[:3], CONTROLS, 1)
    assert [row.group for row in ended] == [None] * 4
    assert ended[1].color == red and ended[3] == rows[3]
    assert len({row.color for row in ended[:3]}) == 3
    left = loosened(rows, rows[1:2], CONTROLS, 1)
    assert left[1].color != red and left[1].group is None
    assert [left[0], left[2]] == [rows[0], rows[2]]


def test_a_selection_packs_onto_the_controls_from_its_target_on() -> None:
    assert packed(CONTROLS, {"k9", "k3", "k1"}, "k5") == {"k1": "k5", "k3": "k6", "k9": "k7"}
    assert packed(CONTROLS, {"k2", "k1"}, "k1") == {}
    assert packed(CONTROLS, {"k1", "k2", "k3"}, "k23") == {"k1": "k23", "k2": "k24"}
    assert packed(CONTROLS, {"k1", "b1"}, "s1") == {"k1": "s1", "b1": "s2"}
    assert packed(CONTROLS, {"k1"}, "ghost") == {}


def test_rows_join_and_leave_a_group_and_a_new_group_gets_a_free_name() -> None:
    rows = [Row("k1", "a:X", group="group1"), Row("k2", "a:Y"), Row("k3", "a:Z", group="group3")]
    assert unused(rows) == "group2"
    assert unused([]) == "group1"
    assert grouped(rows, rows[1:], "group2") == [rows[0], Row("k2", "a:Y", group="group2"), Row("k3", "a:Z", group="group2")]
    assert grouped(rows, rows[:1], None) == [Row("k1", "a:X"), rows[1], rows[2]]


def test_a_dropped_par_that_has_a_row_keeps_its_group_and_color() -> None:
    rows = [Row("k1", "a:X", 1, color="ff0000", group="a"), Row("k2", "a:Y", 1, color="ff0000", group="a")]
    assert assign(rows, CONTROLS, "k9", ["a:X"], 1) == [rows[1], rows[0]._replace(control="k9")]
    assert assign(rows, CONTROLS, "k9", ["a:X"], 2)[-1] == Row("k9", "a:X", 2)
