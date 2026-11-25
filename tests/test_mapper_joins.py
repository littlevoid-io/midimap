"""Mapper joins: the pars an operator gets after it has a group join that group; pars it had do not. `Joins` on the
ports in memory (`edit_world.py`). An auto group from a start control."""
from __future__ import annotations

from edit_world import Desk
from littlelib.midi.mapper.core.automap import Group, joined, lay
from littlelib.midi.mapper.core.joins import Joins, Source, grown
from littlelib.midi.mapper.core.params import Param
from littlelib.midi.mapper.core.rows import Row
from mapper_helpers import lcxl3

MANUAL = [Row("k1", "a:X", 1, color="ff0000", group="a"), Row("k2", "b:Y", 1)]
X, PERIOD = Param("a:X", "X", "float"), Param("a:Period", "Period", "float")


def test_a_par_the_operator_did_not_have_joins_its_group() -> None:
    _, known = grown(MANUAL, {}, {"a": Source(frozenset({"a:X"}), [X])}, lcxl3(), 1)
    rows, known = grown(MANUAL, known, {"a": Source(frozenset({"a:X", "a:Period"}), [X, PERIOD])}, lcxl3(), 1)
    assert rows == [*MANUAL, Row("k3", "a:Period", 1, color="ff0000", group="a")]
    assert known == {"a": frozenset({"a:X", "a:Period"})}


def test_a_par_that_gets_enabled_joins_no_group() -> None:
    # A noise TOP enables `Period` when its `Type` leaves `random`: the par was there, not offered.
    present = frozenset({"a:X", "a:Period"})
    _, known = grown(MANUAL, {}, {"a": Source(present, [X])}, lcxl3(), 1)
    rows, _ = grown(MANUAL, known, {"a": Source(present, [X, PERIOD])}, lcxl3(), 1)
    assert rows == MANUAL


def test_a_par_disabled_and_enabled_again_does_not_come_back_after_a_clear() -> None:
    present = frozenset({"a:X", "a:Period"})
    _, known = grown(MANUAL, {}, {"a": Source(present, [X, PERIOD])}, lcxl3(), 1)
    _, known = grown(MANUAL, known, {"a": Source(present, [X])}, lcxl3(), 1)
    rows, _ = grown(MANUAL, known, {"a": Source(present, [X, PERIOD])}, lcxl3(), 1)
    assert rows == MANUAL


def test_an_operator_new_to_the_check_adds_none() -> None:
    rows, known = grown(MANUAL, {}, {"a": Source(frozenset({"a:X", "a:Period"}), [X, PERIOD])}, lcxl3(), 1)
    assert rows == MANUAL
    assert known == {"a": frozenset({"a:X", "a:Period"})}


def test_a_check_adds_a_new_par_of_a_grouped_operator_as_one_undo_step() -> None:
    desk = Desk([Row("k1", "noise1:Amp", 1, group="noise1")], noise1={"Amp": 0.5})
    joins = Joins(desk.map)
    assert joins.check() is None
    desk.grow("noise1", "Seed")
    desk.undo.commit(joins.check())
    assert desk.targets() == [("k1", "noise1:Amp", 1, "noise1"), ("k2", "noise1:Seed", 1, "noise1")]
    assert ([name for name, _ in desk.history.steps], joins.check()) == (["Add parameter to group"], None)
    desk.history.undo()
    assert desk.targets() == [("k1", "noise1:Amp", 1, "noise1")]


def test_a_group_of_two_operators_or_of_the_mapper_gets_no_new_par() -> None:
    rows = [Row("k1", "noise1:Amp", 1, group="noise1"), Row("k2", "geo1:Tx", 1, group="noise1"),
            Row("k3", "mapper:Page", 1, group="mapper")]
    desk = Desk(rows, noise1={"Amp": 0.5}, geo1={"Tx": 0.0})
    desk.registry.add("mapper", {"Page": 1.0}, inside=True)
    joins = Joins(desk.map)
    joins.check()
    desk.grow("noise1", "Seed")
    desk.grow("mapper", "Pagenext")
    assert joins.check() is None


def test_an_auto_group_from_a_bound_control_starts_at_the_next_free_one() -> None:
    params = [Param("a:X", "X", "float"), Param("a:Y", "Y", "float")]
    laid = lay(Group("a", "k3", 1), params, lcxl3(), [Row("k3", "b:X", 1), Row("k4", "b:Y")])
    assert laid.rows == (Row("k5", "a:X", 1), Row("k6", "a:Y", 1))


def test_a_new_par_joins_its_group_after_its_last_row_in_its_color() -> None:
    manual = [Row("k1", "a:X", 1, color="ff0000", group="a"), Row("k2", "b:Y", 1), Row("k3", "a:Z", 1, group="a")]
    params = [Param("a:X", "X", "float"), Param("a:New", "New", "float"), Param("a:Z", "Z", "float"),
              Param("a:On", "On", "toggle")]
    assert joined(manual, "a", params, lcxl3(), 1) == [*manual, Row("k4", "a:New", 1, color="ff0000", group="a"),
                                                        Row("b1", "a:On", 1, color="ff0000", group="a")]
