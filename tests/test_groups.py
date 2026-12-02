"""midimap groups (`core/groups.py`) on the ports in memory (`edit_world.py`): an operator mapped as a group, its edits
as undo steps, its layout in dialog order, and the auto group moved, sorted and saved to the map."""
from __future__ import annotations

from midimap.core.drops import Dropped
from midimap.core.groups import Groups
from midimap.core.rows import Row
from midimap.core.sections import Section, sections

from .edit_world import Desk

NOISE = {"Amp": 0.5, "Seed": 1.0}


def cells(desk: Desk) -> list[tuple[str, str, str | None, str | None]]:
    """Control, target, group and color of every row of the map."""
    return [(row.control, row.target, row.group, row.color) for row in desk.map.all]


def whole(desk: Desk, owners: list[object]) -> list[Section]:
    """The sections of a drop of `owners`."""
    return sections(desk.map, Dropped([], owners))


def test_an_operator_maps_as_a_group_in_one_color_and_its_edits_are_undo_steps() -> None:
    desk = Desk([Row("k1", "geo1:Tx", 1)], noise1=NOISE, geo1={"Tx": 0.0})
    groups = Groups(desk.map)
    desk.undo.commit(groups.add(whole(desk, [desk.registry.owners[0]]), "k3"))
    assert cells(desk)[1:] == [("k3", "noise1:Amp", "noise1", "ff0000"), ("k4", "noise1:Seed", "noise1", "ff0000")]
    desk.undo.commit(groups.move("noise1", "k9"))
    desk.undo.commit(groups.rename("noise1", "fx"))
    desk.undo.commit(groups.color("fx", "00ff00"))
    assert cells(desk)[1:] == [("k9", "noise1:Amp", "fx", "00ff00"), ("k10", "noise1:Seed", "fx", "00ff00")]
    desk.undo.commit(groups.ungroup("fx"))
    assert cells(desk)[1:] == [("k9", "noise1:Amp", None, "00ff00"), ("k10", "noise1:Seed", None, "ff0000")]
    assert [name for name, _ in desk.history.steps] == ["Map operator", "Move group", "Rename group", "Color group",
                                                         "Ungroup"]
    assert groups.rename("fx", "") is None


def test_a_mapped_operator_takes_its_rows_along_and_midimap_is_left_out() -> None:
    desk = Desk([Row("k1", "geo1:Tx", 1)], noise1=NOISE, geo1={"Tx": 0.0}, midimap={"Page": 1.0})
    desk.registry.owners[-1].inside = True
    desk.store.page = 2
    planned = Groups(desk.map).add(whole(desk, list(desk.registry.owners)), "k3")
    assert [(row.control, row.target, row.page, row.group) for row in planned.after[0]] == [
        ("k3", "noise1:Amp", 2, "noise1"), ("k4", "noise1:Seed", 2, "noise1"), ("k5", "geo1:Tx", 2, "geo1")]
    assert planned.page is None


def test_a_sort_lays_a_group_out_in_dialog_order_and_a_removal_drops_its_rows() -> None:
    rows = [Row("k5", "noise1:Seed", 1, group="noise1"), Row("k2", "noise1:Amp", 1, group="noise1")]
    desk = Desk(rows, noise1=NOISE)
    groups = Groups(desk.map)
    assert [param.target for param in groups.params("noise1")] == ["noise1:Amp", "noise1:Seed"]
    desk.undo.commit(groups.sort("noise1"))
    assert cells(desk) == [("k2", "noise1:Amp", "noise1", None), ("k3", "noise1:Seed", "noise1", None)]
    desk.undo.commit(groups.remove("noise1"))
    assert desk.map.all == []


def test_the_auto_group_moves_sorts_and_saves_to_the_map_as_undo_steps() -> None:
    desk = Desk([Row("k1", "geo1:Tx", 1)], noise1=NOISE, geo1={"Tx": 0.0})
    desk.registry.selected = desk.registry.owners[0]
    desk.map.followed.track(1, "k3")
    desk.bind()
    groups = Groups(desk.map)
    desk.undo.commit(groups.restart("k9"))
    desk.undo.commit(groups.resort())
    assert [(row.control, row.target) for row in desk.map.followed.groups()[0].rows] == [
        ("k9", "noise1:Amp"), ("k10", "noise1:Seed")]
    desk.undo.commit(groups.release(keep=True))
    assert (cells(desk)[1:], desk.map.followed.groups()) == (
        [("k9", "noise1:Amp", "noise1", "ff0000"), ("k10", "noise1:Seed", "noise1", "ff0000")], [])
    desk.history.undo()
    assert (len(desk.map.all), len(desk.map.followed.groups())) == (1, 1)
    assert [name for name, _ in desk.history.steps] == ["Move auto-map"]
