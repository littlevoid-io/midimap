"""Mapper pages: pages moved and removed, the auto group on them, the device title, Shift with the page buttons."""
from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING, Any, cast

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.comp.pages import Pages
from littlelib.midi.mapper.core.automap import (
    Group,
    groupWithoutPage,
    groupWithPageMoved,
)
from littlelib.midi.mapper.core.display import titleLines
from littlelib.midi.mapper.core.events import Action, Input, Write
from littlelib.midi.mapper.core.pages import pageNote, shownAfterRemoval
from littlelib.midi.mapper.core.params import ACTION
from littlelib.midi.mapper.core.rows import (
    Row,
    parseMap,
    renumbered,
    withoutPage,
    withPageMoved,
)
from littlelib.midi.mapper.core.session import Session
from littlelib.midi.mapper.panel.edits import acted
from mapper_helpers import binding, lcxl3, vectors

if TYPE_CHECKING:
    from littlelib.midi.mapper.comp.mapping import Mapping
    from littlelib.midi.mapper.core.protocol import Act
    from littlelib.midi.mapper.mapper import MapperExt

ROWS = [Row("pagedown", "page.next"), Row("k1", "a:X", 1), Row("k1", "a:Y", 2), Row("k2", "a:Z", 3)]


def press(session: Session, control: str) -> list[Write | Action]:
    return session.input(Input(control, 1.0), lambda target: 0.0) + session.input(Input(control, 0.0), lambda target: 0.0)


@pytest.mark.parametrize(("moved", "to", "after"), [(1, 3, [3, 1, 2, 4]), (3, 1, [2, 3, 1, 4]), (2, 2, [1, 2, 3, 4]),
                                                    (4, 1, [2, 3, 4, 1])])
def test_a_moved_page_takes_its_place_and_the_pages_between_close_the_gap(moved: int, to: int, after: list[int]) -> None:
    assert [renumbered(page, moved, to) for page in (1, 2, 3, 4)] == after


def test_a_moved_page_keeps_its_rows_and_rows_without_a_page_stay() -> None:
    assert withPageMoved(ROWS, 1, 3) == [ROWS[0], Row("k1", "a:X", 3), Row("k1", "a:Y", 1), Row("k2", "a:Z", 2)]
    pinned = [Row("k1", "a:P", pin=True), Row("k2", "a:Q")]
    assert withPageMoved(pinned, 1, 2) == pinned


def test_a_removed_page_loses_its_rows_and_the_pages_after_it_move_back() -> None:
    assert withoutPage(ROWS, 2) == [ROWS[0], ROWS[1], Row("k2", "a:Z", 2)]
    assert withoutPage(ROWS, 4) == ROWS


@pytest.mark.parametrize(("shown", "removed", "after"), [(3, 1, 2), (3, 3, 2), (2, 3, 2), (1, 1, 1), (4, 2, 3)])
def test_a_removal_keeps_the_page_shown_or_shows_the_one_before(shown: int, removed: int, after: int) -> None:
    assert shownAfterRemoval(shown, removed) == after


def test_any_page_can_be_removed_and_the_page_shown_stays() -> None:
    auto = SimpleNamespace(removePage=lambda page: None, save=lambda: None, restore=lambda saved: None)
    mapping = SimpleNamespace(state=lambda: (ROWS, None), page=lambda: 3, rows=ROWS, auto=auto)
    removal = Pages(cast("Mapping", mapping)).remove(1)
    assert (removal.after, removal.page) == (([ROWS[0], Row("k1", "a:Y", 1), Row("k2", "a:Z", 2)], None), 2)


def test_the_auto_group_follows_its_pages_and_loses_the_rows_of_a_removed_one() -> None:
    group = Group("a", "k1", 2, (Row("k1", "a:X", 2), Row("k2", "a:Y", 3)))
    assert groupWithPageMoved(group, 3, 1) == group._replace(page=3, rows=(Row("k1", "a:X", 3), Row("k2", "a:Y", 1)))
    assert groupWithPageMoved(group, 2, 3) == group._replace(page=3, rows=(Row("k1", "a:X", 3), Row("k2", "a:Y", 2)))
    assert groupWithoutPage(group, 2) == group._replace(rows=(Row("k2", "a:Y", 2),), cleared=frozenset({"a:X"}))
    assert groupWithoutPage(group, 1).page == 1


def test_a_device_shows_a_note_on_a_draft_and_on_an_empty_page() -> None:
    rows = [Row("pagedown", "page.next"), Row("k1", "a:X", 1), Row("k1", "a:Y", 3)]
    assert [pageNote(rows, [], page) for page in (1, 2, 3, 4)] == ["", "Empty", "", "Draft"]


@pytest.mark.parametrize("case", vectors("titles"))
def test_the_device_title_shows_the_preset_or_free_and_the_page(case: dict[str, Any]) -> None:
    manual = [Row(*cells) for cells in case["manual"]]
    assert titleLines(case["preset"], manual, [], case["page"]) == tuple(case["lines"])


def test_the_device_title_counts_the_pages_of_the_auto_group() -> None:
    group = Group("a", "k1", 2, (Row("k1", "a:X", 2),))
    assert titleLines("intro", [Row("k1", "b:X", 1)], [group], 2) == ("intro", "Page 2 / 2", "")


def test_shift_turns_the_page_buttons_into_jumps_to_the_last_and_first_page() -> None:
    session = Session(lcxl3())
    session.bind([binding("pagedown", "page.next", ACTION), binding("pageup", "page.previous", ACTION)])
    assert press(session, "pagedown") == [Action("page.next")]
    session.input(Input("shift", 1.0), lambda target: 0.0)
    assert [press(session, "pagedown"), press(session, "pageup")] == [[Action("page.last")], [Action("page.first")]]
    session.input(Input("shift", 0.0), lambda target: 0.0)
    assert press(session, "pageup") == [Action("page.previous")]


@pytest.mark.parametrize(("page", "pages", "first", "last"), [(3, 4, 1, 4), (5, 4, 1, 4), (1, 1, 1, 1), (2, 1, 1, 1)])
def test_first_and_last_show_a_page_without_an_edit(page: int, pages: int, first: int, last: int) -> None:
    mapping = SimpleNamespace(state=lambda: ([], None), page=lambda: page, pages=lambda: pages)
    shown = Pages(cast("Mapping", mapping))
    jumps = [shown.act("page.first"), shown.act("page.last")]
    assert [(plan.page, plan.changes()) for plan in jumps] == [(first, False), (last, False)]


def moving(shown: int, moves: list[tuple[int, int]]) -> Pages:
    """`Pages` of `ROWS` (3 pages) with the page `shown` and an auto group that adds its page moves to `moves`."""
    auto = SimpleNamespace(movePage=lambda page, to: moves.append((page, to)), save=lambda: None,
                           restore=lambda saved: None)
    mapping = SimpleNamespace(state=lambda: (ROWS, None), page=lambda: shown, pages=lambda: 3, rows=ROWS, auto=auto)
    return Pages(cast("Mapping", mapping))


@pytest.mark.parametrize(("shown", "after"), [(1, 3), (2, 1), (3, 2), (4, 4)])
def test_a_page_move_is_one_plan_and_the_page_shown_stays_shown(shown: int, after: int) -> None:
    moves: list[tuple[int, int]] = []
    move = moving(shown, moves).move(1, 3)
    assert move is not None
    rows = [ROWS[0], Row("k1", "a:X", 3), Row("k1", "a:Y", 1), Row("k2", "a:Z", 2)]
    assert (move.name, move.before, move.after, move.page) == ("Move page", (ROWS, None), (rows, None), after)
    assert moves == [(1, 3)]


@pytest.mark.parametrize(("page", "to"), [(4, 1), (1, 4), (0, 2)])
def test_the_draft_and_pages_beyond_do_not_move(page: int, to: int) -> None:
    moves: list[tuple[int, int]] = []
    assert (moving(1, moves).move(page, to), moves) == (None, [])


def test_the_panel_moves_and_removes_a_page_with_act() -> None:
    pages = SimpleNamespace(move=lambda page, to: ("move", page, to), remove=lambda page: ("remove", page))
    mapper = cast("MapperExt", SimpleNamespace(Pages=pages))
    edits: list[Act] = [{"type": "act", "target": {"kind": "page", "name": "2"}, "action": action, "control": "",
                         "insert": False, "page": 1} for action in ("move", "remove", "add")]
    assert [acted(mapper, edit, []) for edit in edits] == [("move", 2, 1), ("remove", 2), None]


@pytest.mark.parametrize("target", ["page.add", "page.remove"])
def test_page_edits_are_no_map_actions(target: str) -> None:
    with pytest.raises(ValueError, match="neither a parameter"):
        parseMap([["control", "target"], ["solo", target]])

