"""midimap pins as plans (`core/pinning.py`) on the ports in memory (`edit_world.py`): bindings and groups pinned and
unpinned, a pin that does not fit, and the auto rows where the rows in the way land."""
from __future__ import annotations

from midimap.core.editing import Edits
from midimap.core.groups import Groups
from midimap.core.pinning import Pins
from midimap.core.pins import TOO_LARGE
from midimap.core.rows import Row

from .edit_world import Desk

NOISE, GEO = {"Amp": 0.5, "Seed": 1.0}, {"Tx": 0.0, "Ty": 0.0}


def pins(desk: Desk) -> Pins:
    return Pins(desk.map, Groups(desk.map))


def cells(desk: Desk) -> list[tuple[str, str, int | None, bool]]:
    """Control, target, page and pin of every row of the map."""
    return [(row.control, row.target, row.page, row.pin) for row in desk.map.all]


def test_a_pinned_binding_moves_the_row_in_its_way_and_unpins_onto_the_page_shown() -> None:
    rows = [Row("k1", "noise1:Amp", 1, group="noise1"), Row("k2", "noise1:Seed", 2, group="noise1"),
            Row("k2", "geo1:Tx", 1)]
    desk = Desk(rows, noise1=NOISE, geo1=GEO)
    desk.undo.commit(pins(desk).bindings(["k2"], True))
    assert cells(desk) == [("k1", "noise1:Amp", 1, False), ("k3", "noise1:Seed", 2, False), ("k2", "geo1:Tx", None, True)]
    desk.undo.commit(pins(desk).bindings(["k2"], False))
    assert cells(desk)[2] == ("k2", "geo1:Tx", 1, False)
    assert [name for name, _ in desk.history.steps] == ["Pin binding", "Unpin binding"]


def test_a_pinned_group_is_laid_out_once_and_unpins_onto_the_page_shown() -> None:
    rows = [Row("k1", "noise1:Amp", 1, group="noise1"), Row("k1", "noise1:Seed", 2, group="noise1")]
    desk = Desk(rows, noise1=NOISE)
    desk.undo.commit(pins(desk).group("noise1", True))
    assert cells(desk) == [("k1", "noise1:Amp", None, True), ("k2", "noise1:Seed", None, True)]
    desk.undo.commit(pins(desk).group("noise1", False))
    assert cells(desk) == [("k1", "noise1:Amp", 1, False), ("k2", "noise1:Seed", 1, False)]


def test_a_group_larger_than_a_page_is_refused_with_a_note() -> None:
    controls = [f"k{index}" for index in range(1, 25)] + [f"s{index}" for index in range(1, 9)]
    rows = [Row(control, f"big:P{index}", 1, group="big") for index, control in enumerate(controls)]
    desk = Desk([*rows, Row("k1", "big:P32", 2, group="big")], big={f"P{index}": 0.0 for index in range(33)})
    planned = pins(desk).group("big", True)
    assert (planned.note, planned.changes()) == (TOO_LARGE, False)


def test_an_auto_row_where_a_row_in_the_way_lands_is_cleared() -> None:
    desk = Desk([Row("k2", "geo1:Tx", 1), Row("k2", "geo1:Ty", 2)], noise1=NOISE, geo1=GEO)
    desk.registry.selected = desk.registry.owners[0]
    desk.map.followed.track(2, "k3")
    desk.bind()
    desk.undo.commit(pins(desk).bindings(["k2"], True))
    assert cells(desk) == [("k2", "geo1:Tx", None, True), ("k3", "geo1:Ty", 2, False)]
    assert [(row.control, row.target) for row in desk.map.followed.groups()[0].rows] == [("k4", "noise1:Seed")]


def test_a_binding_that_joins_a_pinned_group_is_pinned_and_moves_the_row_in_its_way() -> None:
    rows = [Row("k1", "noise1:Amp", group="g", pin=True), Row("k2", "noise1:Seed", 1), Row("k2", "geo1:Tx", 2)]
    desk = Desk(rows, noise1=NOISE, geo1=GEO)
    desk.undo.commit(Edits(desk.map).gather(["k1", "k2"]))
    assert cells(desk) == [("k1", "noise1:Amp", None, True), ("k2", "noise1:Seed", None, True), ("k3", "geo1:Tx", 2, False)]
    assert desk.map.all[1].group == "g"


def test_a_binding_that_does_not_fit_joins_unpinned_and_an_unpin_keeps_every_control() -> None:
    controls = [f"k{index}" for index in range(2, 25)] + [f"s{index}" for index in range(1, 9)]
    full = [Row(control, f"big:P{index}", 2) for index, control in enumerate(controls)]
    rows = [Row("k1", "noise1:Amp", group="g", pin=True), Row("k2", "noise1:Seed", 1), Row("k2", "geo1:Tx"), *full[1:]]
    desk = Desk(rows, noise1=NOISE, geo1=GEO, big={f"P{index}": 0.0 for index in range(31)})
    desk.undo.commit(Edits(desk.map).gather(["k1", "k2"]))
    assert cells(desk)[:2] == [("k1", "noise1:Amp", None, True), ("k2", "noise1:Seed", 1, False)]
    desk.undo.commit(pins(desk).group("g", False))
    assert cells(desk)[:3] == [("k1", "noise1:Amp", 1, False), ("k2", "noise1:Seed", 1, False), ("k2", "geo1:Tx", None, False)]
