"""midimap sections (`core/sections.py`) on the ports in memory (`edit_world.py`): an operator dropped as one group, one
per page or the page its dialog shows (`Dropoperator`), Alt as the other way or the page of a dropped par, and what
follows the name `<owner path>:<page>`: joins and renames."""
from __future__ import annotations

from midimap.core.drops import Dropped, planned, refusal
from midimap.core.joins import Joins
from midimap.core.notes import NO_PAGE_PARS
from midimap.core.params import Param
from midimap.core.protocol import Drop
from midimap.core.registry import Owner
from midimap.core.rows import Row, renamed
from midimap.core.sections import chosen

from .edit_world import Desk

PAGES = {"Amp": "Noise", "Seed": "Noise", "Tx": "Transform", "Go": "Transform"}
DROP: Drop = {"type": "drop", "control": "k3", "insert": False}


def paged(rows: list[Row] | None = None) -> tuple[Desk, Owner]:
    """A desk with the operator `noise1`: two pars on the page `Noise`, a float and a pulse on `Transform`."""
    desk = Desk(rows or [], noise1=dict.fromkeys(PAGES, 0.0))
    owner = desk.registry.owners[0]
    for name, page in PAGES.items():
        owner.pars[name].shape = Param("", "", "pulse" if name == "Go" else "float", group=page)
    return desk, owner


def dropped(desk: Desk, items: Dropped) -> list[tuple[str, str, int | None, str | None]]:
    desk.undo.commit(planned(desk.host, DROP, items, []))
    return desk.targets()


def test_an_operator_maps_as_one_group_or_by_the_menu_as_one_per_page() -> None:
    desk, owner = paged()
    assert {row[3] for row in dropped(desk, Dropped([], [owner]))} == {"noise1"}
    desk, owner = paged()
    desk.store.choices["Dropoperator"] = "pages"
    assert dropped(desk, Dropped([], [owner])) == [
        ("k3", "noise1:Amp", 1, "noise1:Noise"), ("k4", "noise1:Seed", 1, "noise1:Noise"),
        ("k5", "noise1:Tx", 1, "noise1:Transform"), ("b1", "noise1:Go", 1, "noise1:Transform")]
    assert len({row.color for row in desk.map.all}) == 2


def test_alt_maps_the_page_the_dialog_shows_or_the_page_of_a_par() -> None:
    desk, owner = paged()
    owner.shown = "Transform"
    assert dropped(desk, Dropped([], [owner], True)) == [
        ("k3", "noise1:Tx", 1, "noise1:Transform"), ("b1", "noise1:Go", 1, "noise1:Transform")]
    assert dropped(desk, Dropped([owner.pars["Seed"]], [], True))[2:] == [
        ("k4", "noise1:Amp", 1, "noise1:Noise"), ("k5", "noise1:Seed", 1, "noise1:Noise")]
    assert [row[:2] for row in dropped(desk, Dropped([owner.pars["Seed"]], []))] == [
        ("b1", "noise1:Go"), ("k4", "noise1:Amp"), ("k3", "noise1:Seed")]


def test_the_menu_maps_the_page_shown_and_alt_is_the_other_way() -> None:
    desk, owner = paged()
    owner.shown = "Noise"
    assert [chosen(desk.map, held) for held in (0, 1, 2)] == ["all", "current", "pages"]
    for mode, other in (("pages", "current"), ("current", "pages")):
        desk.store.choices["Dropoperator"] = mode
        assert [chosen(desk.map, held) for held in (0, 1, 2)] == [mode, "all", other]
    assert dropped(desk, Dropped([], [owner])) == [
        ("k3", "noise1:Amp", 1, "noise1:Noise"), ("k4", "noise1:Seed", 1, "noise1:Noise")]
    assert {row[3] for row in dropped(desk, Dropped([], [owner], True))} == {"noise1"}


def test_alt_on_a_page_that_offers_nothing_is_refused() -> None:
    desk, owner = paged()
    owner.shown = "Common"
    for name in ("Amp", "Seed"):
        owner.pars[name].offered = False
    items = Dropped([], [owner], True)
    assert (refusal(desk.host, items), refusal(desk.host, Dropped([owner.pars["Amp"]], [], True))) == (
        NO_PAGE_PARS, NO_PAGE_PARS)
    assert (dropped(desk, items), refusal(desk.host, Dropped([owner.pars["Tx"]], [], True))) == ([], "")


def test_a_new_par_joins_the_group_of_its_page_alone() -> None:
    rows = [Row("k1", "noise1:Amp", 1, group="noise1:Noise"), Row("k2", "noise1:Tx", 1, group="noise1:Transform")]
    desk, _ = paged(rows)
    joins = Joins(desk.map)
    assert joins.check() is None
    desk.grow("noise1", "Period").shape = Param("", "", "float", group="Noise")
    desk.undo.commit(joins.check())
    assert desk.targets()[2:] == [("k3", "noise1:Period", 1, "noise1:Noise")]


def test_the_group_of_a_page_follows_a_rename_of_its_operator() -> None:
    rows = [Row("k1", "noise1:Amp", group="noise1:Noise"), Row("k2", "noise1:Tx", group="noise10"),
            Row("k3", "noise1:Go", group="noise1")]
    after = renamed(rows, {"noise1:Amp": "fx:Amp", "noise1:Tx": "fx:Tx", "noise1:Go": "fx:Go"})
    assert [(row.target, row.group) for row in after] == [
        ("fx:Amp", "fx:Noise"), ("fx:Tx", "noise10"), ("fx:Go", "fx")]


def test_alt_held_marks_what_is_dragged_and_what_is_dropped_next() -> None:
    desk, owner = paged()
    drags = desk.host.drags
    drags.hover(Dropped([], [owner]))
    drags.switch(True)
    assert drags.hovered == Dropped([], [owner], True)
    drags.drop(Dropped([], [owner]), 0.5, 0.5)
    assert drags.landed({"type": "hit", "id": 1, "control": "k3", "insert": False})[1] == Dropped([], [owner], True)
    drags.switch(0)
    drags.hover(Dropped([], [owner]))
    assert drags.hovered == Dropped([], [owner])


def test_a_drop_in_sequence_fills_the_controls_from_the_drop_on_whatever_their_kind() -> None:
    desk, owner = paged()
    assert [row[:2] for row in dropped(desk, Dropped([], [owner]))] == [
        ("k3", "noise1:Amp"), ("k4", "noise1:Seed"), ("k5", "noise1:Tx"), ("b1", "noise1:Go")]
    desk, owner = paged()
    desk.store.flags["Dropinsequence"] = True
    assert [row[:2] for row in dropped(desk, Dropped([], [owner]))] == [
        ("k3", "noise1:Amp"), ("k4", "noise1:Seed"), ("k5", "noise1:Tx"), ("k6", "noise1:Go")]
    joins = Joins(desk.map)
    assert joins.check() is None
    desk.grow("noise1", "Late").shape = Param("", "", "toggle")
    desk.undo.commit(joins.check())
    assert desk.targets()[-1][:2] == ("k7", "noise1:Late")
    desk.undo.commit(desk.host.groups.move("noise1", "b1"))
    assert [row[0] for row in desk.targets()] == ["b1", "b2", "b3", "b4", "b5"]
