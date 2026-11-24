"""A rename of a target owner, as `opexec_targets` reports it: `onNameChange`, then `onPathChange`, each binding again
before `datexec_tables` loads the rewritten `table_map`; the bind expression in between; the default rows of a new
map. `Mapping` runs on stand-ins for the TD objects."""
from __future__ import annotations

from types import SimpleNamespace
from typing import cast

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.comp.controls import bindExpression
from littlelib.midi.mapper.comp.mapping import Mapping
from littlelib.midi.mapper.core.actions import SHIFTED
from littlelib.midi.mapper.core.holds import Holds
from littlelib.midi.mapper.core.layers import within
from littlelib.midi.mapper.core.rows import MAP_COLUMNS, Row, parseMap, toCells
from mapper_helpers import lcxl3

import __main__


class Operator:
    def __init__(self, path: str, names: tuple[str, ...] = ()):
        self.path = path
        self.par = SimpleNamespace(**{name: Parameter(self, name) for name in names})

    def asType(self, kind: type) -> Operator:
        return self


class Parameter:
    """A float par; the object stays valid across a rename of its owner, as in TouchDesigner."""

    page = None
    valid = True
    isMenu = isPulse = isMomentary = isToggle = isInt = False
    isNumber = True
    normMin, normMax = 0.0, 1.0
    subLabel = ""

    def __init__(self, owner: Operator, name: str):
        self.owner, self.name, self.label = owner, name, name


class Root(Operator):
    def __init__(self, path: str, children: list[Operator]):
        super().__init__(path)
        self.children = children

    def op(self, path: str) -> Operator | None:
        return next((child for child in self.children if child.path == f"{self.path}/{path}"), None)


class Cell:
    def __init__(self, val: str):
        self.val = val


class Table(Operator):
    """`table_map`; counts the writes."""

    def __init__(self, cells: list[list[str]]):
        super().__init__("/mapper/table_map")
        self.lines = [[Cell(value) for value in line] for line in cells]
        self.writes = 0

    @property
    def numRows(self) -> int:
        return len(self.lines)

    def rows(self) -> list[list[Cell]]:
        return self.lines

    def clear(self) -> None:
        self.writes += 1
        self.lines = []

    def appendRows(self, cells: list[list[str]]) -> None:
        self.lines += [[Cell(value) for value in line] for line in cells]

    def replaceRow(self, index: int, values: list[str]) -> None:
        self.writes += 1
        self.lines[index] = [Cell(value) for value in values]


class Mapper(Operator):
    def __init__(self, root: Root, table: Table):
        super().__init__("/mapper")
        self.par = SimpleNamespace(Root=SimpleNamespace(eval=lambda: root), Followclosegaps=SimpleNamespace(eval=lambda: 0),
                                   Layer=SimpleNamespace(eval=lambda: 1))
        self.table = table

    def opex(self, name: str) -> Table:
        assert name == "table_map"
        return self.table


@pytest.fixture
def world(monkeypatch: pytest.MonkeyPatch) -> tuple[Mapping, Operator, Table]:
    """A map with two rows of `geo1` and one of `noise1`, resolved; `__main__` lends the TD classes `asType` takes."""
    for name in ("COMP", "tableDAT"):
        monkeypatch.setattr(__main__, name, Operator, raising=False)
    geo, noise = Operator("/project/geo1", ("Tx", "Ty")), Operator("/project/noise1", ("Amp",))
    rows = [Row("k1", "geo1:Tx", group="geo1"), Row("k2", "geo1:Ty", group="geo1"), Row("k3", "noise1:Amp")]
    table = Table(toCells(rows))
    mapping = Mapping(cast("COMP", Mapper(Root("/project", [geo, noise]), table)), lambda: None, Holds)
    mapping.load([])
    mapping.resolve()
    return mapping, geo, table


def test_a_rename_is_bound_at_once_and_written_once(world: tuple[Mapping, Operator, Table]) -> None:
    mapping, geo, table = world
    geo.path = "/project/geo2"
    mapping.retarget()
    mapping.retarget()
    params = mapping.resolve()
    renamed = [Row("k1", "geo2:Tx", group="geo2"), Row("k2", "geo2:Ty", group="geo2"), Row("k3", "noise1:Amp")]
    assert mapping.rows == renamed
    assert set(params) == {"geo2:Tx", "geo2:Ty", "noise1:Amp"}
    assert mapping.targets["geo2:Tx"] is geo.par.Tx
    assert parseMap([[cell.val for cell in line] for line in table.rows()]) == renamed
    assert table.writes == 2


def test_the_load_after_a_rename_changes_nothing(world: tuple[Mapping, Operator, Table]) -> None:
    mapping, geo, table = world
    geo.path = "/project/box/geo1"
    mapping.retarget()
    before, writes = list(mapping.rows), table.writes
    mapping.load([])
    mapping.retarget()
    assert set(mapping.resolve()) == {"box/geo1:Tx", "box/geo1:Ty", "noise1:Amp"}
    assert (mapping.rows, table.writes) == (before, writes)


def test_a_bind_without_a_rename_writes_nothing(world: tuple[Mapping, Operator, Table]) -> None:
    mapping, _, table = world
    mapping.retarget()
    assert table.writes == 0


def test_a_renamed_owner_is_moved_until_bound_again(world: tuple[Mapping, Operator, Table]) -> None:
    mapping, geo, _ = world
    assert not mapping.moved()
    geo.path = "/project/geo2"
    assert mapping.moved()
    mapping.retarget()
    mapping.resolve()
    assert not mapping.moved()


def test_a_bind_expression_finds_its_owner_by_id_at_its_path(world: tuple[Mapping, Operator, Table]) -> None:
    _, geo, _ = world
    expression = bindExpression(7, "/project/geo1", "Tx")
    lookup = {7: geo}.get
    assert eval(expression, {"op": lookup}) is geo.par.Tx
    geo.path = "/project/geo2"
    assert eval(expression, {"op": lookup}) is None
    assert eval(expression, {"op": {}.get}) is None


def test_a_new_map_gets_the_default_rows_of_the_profile(world: tuple[Mapping, Operator, Table]) -> None:
    mapping, _, table = world
    table.lines = []
    mapping.load(lcxl3())
    assert mapping.rows == [Row("pageup", "page.previous"), Row("pagedown", "page.next"), Row("shift", "layer.shift")]
    assert [row.target for row in within(mapping.all, SHIFTED)] == ["page.first", "page.last", "layer.previous", "layer.next"]
    assert len(mapping.all) == 7
    table.lines = [[Cell(name) for name in MAP_COLUMNS]]
    mapping.load(lcxl3())
    assert mapping.all == []
