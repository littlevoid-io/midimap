"""A rename of a target owner, as `opexec_targets` reports it: `onNameChange`, then `onPathChange`, each binding again
before `datexec_tables` loads the rewritten `table_map`; the bind expression in between; the default rows of a new
map. `Mapping` runs on the ports in memory."""
from __future__ import annotations

from types import SimpleNamespace

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.comp.controls import bindExpression
from littlelib.midi.mapper.core.actions import SHIFTED
from littlelib.midi.mapper.core.holds import Holds
from littlelib.midi.mapper.core.layers import within
from littlelib.midi.mapper.core.mapping import Mapping
from littlelib.midi.mapper.core.memory import MemoryStore
from littlelib.midi.mapper.core.registry import Owner, Registry
from littlelib.midi.mapper.core.rows import MAP_COLUMNS, Row, parseMap, toCells
from mapper_helpers import lcxl3


class Store(MemoryStore):
    """`table_map`; counts the writes."""

    def __init__(self, cells: list[list[str]]):
        super().__init__(cells)
        self.writes = 0

    def fill(self, cells: list[list[str]]) -> None:
        self.writes += 1
        super().fill(cells)


@pytest.fixture
def world() -> tuple[Mapping, Owner, Store]:
    """A map with two rows of `geo1` and one of `noise1`, resolved."""
    registry = Registry()
    geo = registry.add("geo1", {"Tx": 0.0, "Ty": 0.0})
    registry.add("noise1", {"Amp": 0.0})
    rows = [Row("k1", "geo1:Tx", group="geo1"), Row("k2", "geo1:Ty", group="geo1"), Row("k3", "noise1:Amp")]
    store = Store(toCells(rows))
    mapping = Mapping(store, registry, registry, lambda: None, Holds)
    mapping.load([])
    mapping.resolve()
    return mapping, geo, store


def test_a_rename_is_bound_at_once_and_written_once(world: tuple[Mapping, Owner, Store]) -> None:
    mapping, geo, store = world
    geo.path = "geo2"
    mapping.retarget()
    mapping.retarget()
    params = mapping.resolve()
    renamed = [Row("k1", "geo2:Tx", group="geo2"), Row("k2", "geo2:Ty", group="geo2"), Row("k3", "noise1:Amp")]
    assert mapping.rows == renamed
    assert set(params) == {"geo2:Tx", "geo2:Ty", "noise1:Amp"}
    assert mapping.found["geo2:Tx"] is geo.pars["Tx"]
    assert parseMap(store.cells()) == renamed
    assert store.writes == 1


def test_the_load_after_a_rename_changes_nothing(world: tuple[Mapping, Owner, Store]) -> None:
    mapping, geo, store = world
    geo.path = "box/geo1"
    mapping.retarget()
    before, writes = list(mapping.rows), store.writes
    mapping.load([])
    mapping.retarget()
    assert set(mapping.resolve()) == {"box/geo1:Tx", "box/geo1:Ty", "noise1:Amp"}
    assert (mapping.rows, store.writes) == (before, writes)


def test_a_bind_without_a_rename_writes_nothing(world: tuple[Mapping, Owner, Store]) -> None:
    mapping, _, store = world
    mapping.retarget()
    assert store.writes == 0


def test_a_renamed_owner_is_moved_until_bound_again(world: tuple[Mapping, Owner, Store]) -> None:
    mapping, geo, _ = world
    assert not mapping.moved()
    geo.path = "geo2"
    assert mapping.moved()
    mapping.retarget()
    mapping.resolve()
    assert not mapping.moved()


def test_a_bind_expression_finds_its_owner_by_id_at_its_path() -> None:
    geo = SimpleNamespace(path="/project/geo1", par=SimpleNamespace(Tx=object()))
    expression = bindExpression(7, "/project/geo1", "Tx")
    lookup = {7: geo}.get
    assert eval(expression, {"op": lookup}) is geo.par.Tx
    geo.path = "/project/geo2"
    assert eval(expression, {"op": lookup}) is None
    assert eval(expression, {"op": {}.get}) is None


def test_a_new_map_gets_the_default_rows_of_the_profile(world: tuple[Mapping, Owner, Store]) -> None:
    mapping, _, store = world
    store.table = []
    mapping.load(lcxl3())
    assert mapping.rows == [Row("pageup", "page.previous"), Row("pagedown", "page.next"), Row("shift", "layer.shift")]
    assert [row.target for row in within(mapping.all, SHIFTED)] == ["page.first", "page.last", "layer.previous", "layer.next"]
    assert len(mapping.all) == 7
    store.table = [list(MAP_COLUMNS)]
    mapping.load(lcxl3())
    assert mapping.all == []
