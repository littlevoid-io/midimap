"""midimap pins: pinned rows keep their controls on every page, layouts skip them, and a pin moves the rows in its
way (on their page, else the next page with room; a group moves as a whole)."""
from __future__ import annotations

import pytest  # type: ignore[import-not-found]

from midimap.core.automap import Group, lay, settled
from midimap.core.edit import assign, packed, remapped, shifted
from midimap.core.joins import Source, grown
from midimap.core.pages import onPage
from midimap.core.params import Param
from midimap.core.pins import (
    NO_ROOM,
    TOO_LARGE,
    pin,
    pinnedGroups,
    unpinned,
)
from midimap.core.rows import MAP_COLUMNS, Row, parseMap, toCells

from .helpers import lcxl3

CONTROLS = lcxl3()
# Encoders, then faders: the controls a continuous parameter takes.
CONTINUOUS = [f"k{number}" for number in range(1, 25)] + [f"s{number}" for number in range(1, 9)]


def full(page: int, skip: int = 0) -> list[Row]:
    """A row on every encoder and fader of `page` after the first `skip`."""
    return [Row(control, f"p{page}:{control}", page) for control in CONTINUOUS[skip:]]


def floats(count: int, owner: str = "a") -> list[Param]:
    return [Param(f"{owner}:P{number}", f"P{number}", "float") for number in range(1, count + 1)]


def test_the_pin_column_is_optional_and_round_trips() -> None:
    rows = [Row("k1", "a:X", pin=True), Row("k2", "a:Y", 2)]
    cells = toCells(rows)
    assert cells[1] == ["k1", "a:X", "-", "-", "-", "-", "-", "-", "-", "-", "1"]
    assert parseMap(cells) == rows
    assert parseMap([list(MAP_COLUMNS[:10]), ["k1", "a:X"]]) == [Row("k1", "a:X")]


@pytest.mark.parametrize("line", [["k1", "a:X", "2", "-", "-", "-", "-", "-", "-", "-", "1"],
                                  ["k1", "a:X", "-", "-", "-", "-", "-", "-", "-", "-", "yes"]])
def test_a_pin_needs_one_and_no_page(line: list[str]) -> None:
    with pytest.raises(ValueError, match="pin"):
        parseMap([list(MAP_COLUMNS), line])


def test_a_pinned_row_is_live_on_every_page_and_hides_the_rows_of_its_control() -> None:
    rows = [Row("k1", "a:X", pin=True), Row("k1", "b:Y", 2), Row("k2", "b:Z", 2)]
    assert onPage(rows, 1) == [rows[0]]
    assert onPage(rows, 2) == [rows[0], rows[2]]


def test_drops_and_inserts_skip_pinned_controls() -> None:
    rows = [Row("k2", "p:Pin", pin=True)]
    assert assign(rows, CONTROLS, "k1", ["a:R", "a:G", "a:B"], 1)[1:] == [
        Row("k1", "a:R", 1), Row("k3", "a:G", 1), Row("k4", "a:B", 1)]
    assert assign(rows, CONTROLS, "k2", ["a:R"], 1) == rows
    assert shifted(CONTROLS, {"k1", "k2", "k3"}, "k1", 1, {"k2"}) == {"k1": "k3", "k3": "k4"}
    assert shifted(CONTROLS, {"k1", "k2"}, "k2", 1, {"k2"}) is None


def test_moves_leave_pinned_rows_where_they_are() -> None:
    assert packed(CONTROLS, {"k1", "k2", "k3"}, "k5", {"k2", "k6"}) == {"k1": "k5", "k3": "k7"}
    rows = [Row("k1", "a:X", pin=True)]
    assert remapped(rows, {"k1": "k2"}, 1) == rows


def test_layouts_skip_pinned_controls_and_leave_pinned_rows() -> None:
    blocked = [Row("k1", "x:A", pin=True)]
    group = lay(Group("g", "k1", 1, (Row("k1", "a:P1", 1),)), floats(2), CONTROLS, blocked)
    assert group.rows == (Row("k2", "a:P1", 1), Row("k3", "a:P2", 1))
    manual = [Row("k1", "a:P1", pin=True)]
    assert settled(manual, Group("a", "k1", 1), floats(2), CONTROLS) == [*manual, Row("k2", "a:P2", 1, group="a")]


def test_a_pinned_binding_keeps_its_control_and_moves_the_rows_in_its_way() -> None:
    rows = [Row("k1", "a:X", 1), Row("k1", "b:Y", 2), Row("k1", "c:Z")]
    assert pin(rows, [rows[0]], CONTROLS, [], 1) == [Row("k1", "a:X", pin=True), Row("k2", "b:Y", 2), Row("k3", "c:Z")]


def test_a_row_without_room_on_its_page_goes_to_the_next_page_with_room() -> None:
    rows = [Row("k1", "a:X", 1), *full(2), *full(3, skip=2)]
    assert pin(rows, [rows[0]], CONTROLS, [], 1)[1] == Row("k2", "p2:k1", 3)
    rows = [Row("k1", "a:X", 1), *full(2)]
    assert pin(rows, [rows[0]], CONTROLS, [], 1)[1] == Row("k2", "p2:k1", 3)


def test_a_group_without_room_moves_as_a_whole() -> None:
    members = [Row(control, f"g:{control}", 2, group="g") for control in ("k1", "k2", "k3")]
    rows = [Row("k2", "a:X", 1), *members, *full(2, skip=3)]
    moved = pin(rows, [rows[0]], CONTROLS, [], 1)
    assert isinstance(moved, list)
    assert [row for row in moved if row.group == "g"] == [
        Row("k1", "g:k1", 3, group="g"), Row("k3", "g:k2", 3, group="g"), Row("k4", "g:k3", 3, group="g")]


def test_a_group_with_room_keeps_its_page() -> None:
    rows = [Row("k1", "a:X", 1), Row("k1", "g:A", 2, group="g"), Row("k2", "g:B", 2, group="g")]
    assert pin(rows, [rows[0]], CONTROLS, [], 1)[1:] == [Row("k3", "g:A", 2, group="g"), rows[2]]


def test_a_group_that_shares_controls_across_pages_is_laid_out_once_in_parameter_order() -> None:
    rows = [Row("k1", "g:X", 1, group="g"), Row("k1", "g:Y", 2, group="g"), Row("k2", "g:Z", 2, group="g"),
            Row("k2", "b:W", 1), Row("b1", "g:On", 2, group="g")]
    picked = [row for row in rows if row.group == "g"]
    assert pin(rows, picked, CONTROLS, ["g:Z", "g:X", "g:Y", "g:On"], 1) == [
        Row("k2", "g:X", group="g", pin=True), Row("k3", "g:Y", group="g", pin=True),
        Row("k1", "g:Z", group="g", pin=True), Row("k4", "b:W", 1), Row("b1", "g:On", group="g", pin=True)]


def test_a_group_larger_than_the_free_controls_of_a_kind_is_not_pinned() -> None:
    faders = [Row(f"s{number}", f"x:S{number}", pin=True) for number in range(1, 9)]
    group = [*(Row(f"k{number}", f"g:P{number}", 1, group="g") for number in range(1, 25)), Row("k1", "g:P25", 2, group="g")]
    assert pin(faders + group, group, CONTROLS, [], 1) == TOO_LARGE


def test_a_row_without_a_page_needs_a_control_free_on_every_page() -> None:
    rows = [Row("k1", "a:X", 1), Row("k1", "c:Z"), *full(2, skip=1)]
    assert pin(rows, [rows[0]], CONTROLS, [], 1) == NO_ROOM


def test_unpinned_rows_take_the_page_shown() -> None:
    rows = [Row("k1", "a:X", pin=True), Row("k2", "a:Y", 1)]
    assert unpinned(rows, rows, 3) == [Row("k1", "a:X", 3), rows[1]]
    assert pinnedGroups([Row("k1", "a:X", group="a", pin=True), Row("k2", "b:Y", group="b", pin=True),
                         Row("k3", "b:Z", 1, group="b")]) == {"a"}


def test_a_par_that_joins_a_pinned_group_is_pinned() -> None:
    manual = [Row("k1", "a:P1", group="a", pin=True), Row("k2", "b:Y", 2)]
    _, known = grown(manual, {}, {"a": Source(frozenset({"a:P1"}), floats(1))}, CONTROLS, 1)
    rows, _ = grown(manual, known, {"a": Source(frozenset({"a:P1", "a:P2"}), floats(2))}, CONTROLS, 1)
    assert rows == [manual[0], Row("k3", "b:Y", 2), Row("k2", "a:P2", group="a", pin=True)]


def test_a_pinned_group_does_not_grow_beyond_the_controls_of_its_kind() -> None:
    manual = [Row(control, f"a:P{number}", group="a", pin=True) for number, control in enumerate(CONTINUOUS, start=1)]
    present = frozenset(param.target for param in floats(32))
    _, known = grown(manual, {}, {"a": Source(present, floats(32))}, CONTROLS, 1)
    rows, _ = grown(manual, known, {"a": Source(present | {"a:P33"}, floats(33))}, CONTROLS, 1)
    assert rows == manual


def test_a_target_on_one_control_on_several_pages_is_pinned_in_place() -> None:
    rows = [Row("b1", "g:A", group="g", pin=True), Row("b2", "g:B", 1, group="g"), Row("b2", "g:B", 2, group="g")]
    assert pin(rows, rows, CONTROLS, ["g:B", "g:A"], 2) == [rows[0], Row("b2", "g:B", group="g", pin=True)]
