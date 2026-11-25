"""Actions of the tab bar of the map UI on the host: the parameters `open` reaches (`core/owners.py`), and whether a
sort changes a group (`panel/sorts.py`, with the sort of `core/automap.py`)."""
from __future__ import annotations

from collections import Counter
from typing import Literal

from littlelib.midi.mapper.core.automap import Group, gathered, lay
from littlelib.midi.mapper.core.owners import driven
from littlelib.midi.mapper.core.params import Param
from littlelib.midi.mapper.core.plans import Plan
from littlelib.midi.mapper.core.protocol import Target
from littlelib.midi.mapper.core.rows import Row
from littlelib.midi.mapper.panel.sorts import alters
from mapper_helpers import lcxl3

NOISE = "geo1/noise1"
MANUAL = [
    Row("k1", f"{NOISE}:Amp", 1, group=NOISE),
    Row("k2", f"{NOISE}:Period", 1, group=NOISE),
    Row("k3", f"{NOISE}:Seed", 2, group=NOISE),
    Row("k1", "level1:Gamma", 2),
    Row("k4", "level1:Gamma", 1),
    Row("pageup", "page.previous"),
]
AUTO = [Group("blur1", "k9", 1, (Row("k9", "blur1:Size", 1), Row("b1", "blur1:Extend", 1)))]
Kind = Literal["control", "selection", "group", "auto", "page"]
PARAMS = [Param(f"{NOISE}:{name}", name, "float") for name in ("Amp", "Period", "Seed")]


def opened(kind: Kind, name: str = "", page: int = 1, selected: tuple[str, ...] = ()) -> list[str]:
    target: Target = {"kind": kind, "name": name}
    return driven(MANUAL, AUTO, page, target, list(selected))


def test_a_control_opens_the_parameters_of_its_live_rows() -> None:
    assert opened("control", "k1") == [f"{NOISE}:Amp"]
    assert opened("control", "k1", page=2) == ["level1:Gamma"]
    assert opened("control", "k9") == ["blur1:Size"]


def test_an_action_an_unbound_control_and_a_page_open_nothing() -> None:
    assert opened("control", "pageup") == []
    assert opened("control", "k20") == []
    assert opened("page", "1") == []


def test_a_selection_opens_its_live_rows_each_target_once() -> None:
    assert opened("selection", selected=("k1", "k2", "k9", "pageup")) == [f"{NOISE}:Amp", f"{NOISE}:Period", "blur1:Size"]
    assert opened("selection", page=2, selected=("k1", "k4")) == ["level1:Gamma"]


def test_a_group_opens_its_rows_on_every_page_and_the_auto_group_its_rows() -> None:
    assert opened("group", NOISE) == [param.target for param in PARAMS]
    assert opened("auto", "blur1") == ["blur1:Size", "blur1:Extend"]


def plan(before: list[Row], after: list[Row], group: Group | None = None, laid: Group | None = None) -> Plan:
    return Plan("Sort group", (before, (group, None)), (after, (laid, None)))


def test_a_sort_plan_alters_the_map_only_when_a_row_changes() -> None:
    rows = MANUAL[:3]
    assert not alters(plan(rows, list(reversed(rows))))
    assert alters(plan(rows, [rows[0]._replace(control="k5"), *rows[1:]]))
    group = AUTO[0]
    assert not alters(plan(rows, rows, group, group._replace(rows=tuple(reversed(group.rows)))))
    assert alters(plan(rows, rows, group, group._replace(rows=(group.rows[0]._replace(control="k10"),))))
    assert alters(plan(rows, rows, group, None))


def test_a_group_with_a_gap_is_unsorted_and_sorted_after_its_sort() -> None:
    controls = lcxl3()
    strayed = [Row("k1", f"{NOISE}:Amp", 1, group=NOISE), Row("k3", f"{NOISE}:Period", 1, group=NOISE),
               Row("k2", f"{NOISE}:Seed", 1, group=NOISE)]
    once = gathered(strayed, NOISE, PARAMS, controls, 1)
    assert Counter(once) != Counter(strayed)
    assert [(row.control, row.target) for row in once] == [("k1", f"{NOISE}:Amp"), ("k2", f"{NOISE}:Period"),
                                                           ("k3", f"{NOISE}:Seed")]
    assert Counter(gathered(once, NOISE, PARAMS, controls, 1)) == Counter(once)


def test_a_pinned_group_is_never_unsorted() -> None:
    pinned = [Row("k3", f"{NOISE}:Amp", group=NOISE, pin=True), Row("k1", f"{NOISE}:Period", group=NOISE, pin=True)]
    assert gathered(pinned, NOISE, PARAMS[:2], lcxl3(), 1) == pinned


def test_the_auto_group_is_sorted_after_its_sort() -> None:
    controls = lcxl3()
    group = Group("noise1", "k1", 1, (Row("k2", f"{NOISE}:Amp", 1), Row("k1", f"{NOISE}:Period", 1)))
    once = lay(group, PARAMS, controls, [], compact=True)
    assert Counter(once.rows) != Counter(group.rows)
    assert Counter(lay(once, PARAMS, controls, [], compact=True).rows) == Counter(once.rows)
