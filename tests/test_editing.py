"""midimap binding edits (`core/editing.py`) on the ports in memory (`edit_world.py`): drops with an insert, moves,
packs, clears, colors, curves, groups and defaults as undo steps, and the auto rows under them."""
from __future__ import annotations

from midimap.core.editing import Edits
from midimap.core.rows import Row

from .edit_world import Desk

NOISE, GEO = {"Amp": 0.5, "Seed": 1.0}, {"Tx": 0.0, "Ty": 0.0}


def cells(desk: Desk) -> list[tuple[str, str, str | None, str | None]]:
    """Control, target, group and color of every row of the map."""
    return [(row.control, row.target, row.group, row.color) for row in desk.map.all]


def auto(desk: Desk) -> list[tuple[str, str]]:
    """Control and target of the rows of the auto group."""
    return [(row.control, row.target) for row in desk.map.followed.groups()[0].rows]


def test_an_inserting_drop_moves_the_bindings_down_and_leaves_out_midimap_and_pars_without_a_number() -> None:
    desk = Desk([Row("k1", "geo1:Tx", 1), Row("k2", "geo1:Ty", 1)], noise1=NOISE, geo1=GEO)
    midimap = desk.registry.add("midimap", {"Page": 1.0}, inside=True)
    noise = desk.registry.owners[0]
    noise.pars["Seed"].shape = None
    desk.undo.commit(Edits(desk.map).assign("k1", [*noise.pars.values(), midimap.pars["Page"]], insert=True))
    assert cells(desk) == [("k2", "geo1:Tx", None, None), ("k3", "geo1:Ty", None, None),
                           ("k1", "noise1:Amp", None, "ff0000")]
    assert Edits(desk.map).place("k1", []) is None


def test_a_pack_takes_the_place_of_the_bindings_there_and_moves_packs_and_clears_are_undo_steps() -> None:
    desk = Desk([Row("k1", "geo1:Tx", 1), Row("k2", "geo1:Ty", 1), Row("k3", "noise1:Amp", 1)], noise1=NOISE, geo1=GEO)
    edits = Edits(desk.map)
    desk.undo.commit(edits.move("k1", "k8"))
    desk.undo.commit(edits.pack(["k8", "k3"], "k1"))
    assert [(row.control, row.target) for row in desk.map.all] == [("k2", "geo1:Tx"), ("k1", "noise1:Amp")]
    desk.undo.commit(edits.clear(["k1"]))
    assert [(row.control, row.target) for row in desk.map.all] == [("k2", "geo1:Tx")]
    assert [name for name, _ in desk.history.steps] == ["Move binding", "Move bindings", "Clear binding"]
    assert (edits.move("k9", "k1"), edits.pack(["k2"], "k2")) == (None, None)


def test_colors_curves_and_groups_of_bindings() -> None:
    desk = Desk([Row("k1", "geo1:Tx", 1), Row("k2", "geo1:Ty", 1)], geo1=GEO)
    edits = Edits(desk.map)
    desk.undo.commit(edits.color(["k1", "k2"], "00ff00"))
    desk.undo.commit(edits.curve(["k1"], "Quadratic.In"))
    desk.undo.commit(edits.gather(["k1", "k2"]))
    assert cells(desk) == [("k1", "geo1:Tx", "group1", "ff0000"), ("k2", "geo1:Ty", "group1", "ff0000")]
    assert desk.map.all[0].curve == "Quadratic.In"
    desk.undo.commit(edits.loosen(["k1", "k2"]))
    assert [(row.group, row.color) for row in desk.map.all] == [(None, "ff0000"), (None, "00ff00")]
    assert [name for name, _ in desk.history.steps] == ["Color binding", "Curve binding", "Group bindings",
                                                         "Ungroup bindings"]


def test_bindings_grouped_with_one_group_join_it_in_its_color() -> None:
    rows = [Row("k1", "geo1:Tx", 1, group="g", color="00ff00"), Row("k2", "geo1:Ty", 1, color="0000ff"),
            Row("k3", "noise1:Amp", 1, group="h")]
    desk = Desk(rows, noise1=NOISE, geo1=GEO)
    edits = Edits(desk.map)
    desk.undo.commit(edits.gather(["k1", "k2"]))
    assert cells(desk)[:2] == [("k1", "geo1:Tx", "g", "00ff00"), ("k2", "geo1:Ty", "g", "00ff00")]
    assert desk.history.steps[-1][0] == "Join group"
    desk.undo.commit(edits.gather(["k2", "k3"]))
    assert {row.group for row in desk.map.all if row.control in ("k2", "k3")} == {"group1"}


def test_a_restore_binds_the_default_of_the_profile_on_every_page() -> None:
    desk = Desk([Row("pageup", "geo1:Tx", 2)], geo1=GEO)
    desk.undo.commit(Edits(desk.map).restore(["pageup", "pagedown"]))
    assert [(row.control, row.target, row.page) for row in desk.map.all if row.layer == 1] == [
        ("pageup", "page.previous", None), ("pagedown", "page.next", None)]


def test_edits_clear_move_and_cover_the_auto_rows_of_their_controls() -> None:
    desk = Desk([Row("k1", "geo1:Tx", 1)], noise1=NOISE, geo1=GEO)
    desk.registry.selected = desk.registry.owners[0]
    desk.map.followed.track(1, "k3")
    desk.bind()
    edits = Edits(desk.map)
    desk.undo.commit(edits.clear(["k3"]))
    assert (cells(desk), auto(desk)) == ([("k1", "geo1:Tx", None, None)], [("k4", "noise1:Seed")])
    desk.undo.commit(edits.move("k1", "k4", insert=True))
    assert (desk.map.all[0].control, auto(desk)) == ("k4", [("k5", "noise1:Seed")])
    desk.undo.commit(edits.place("k5", ["page.next"], name="Map action"))
    assert (cells(desk)[1], auto(desk), desk.history.steps[-1][0]) == (("k5", "page.next", None, "ff0000"), [],
                                                                       "Map action")
