"""The surface of the `mapper` COMP (`comp/surface.py`) on stand-ins for its tables, pars and the web link of `panel`,
over the core host in memory (`edit_world.py`): the pages hear of a bind or a flush by a table change, and of the first
of each by a new host also without one (a page welcomed before it got empty tables)."""
from __future__ import annotations

from types import SimpleNamespace
from typing import Any, cast

import littlelib.midi.mapper.comp.surface as surface
import pytest  # type: ignore[import-not-found]
from edit_world import Desk
from littlelib.midi.mapper.comp.surface import CompSurface
from littlelib.midi.mapper.core.host import Host
from littlelib.midi.mapper.core.rows import Row

import __main__


class Table:
    """A table DAT as cells."""

    def __init__(self, cells: list[list[str]]):
        self.cells = [list(row) for row in cells]

    def asType(self, kind: object) -> Table:
        return self

    def rows(self) -> list[list[SimpleNamespace]]:
        return [[SimpleNamespace(val=cell) for cell in row] for row in self.cells]

    def clear(self) -> None:
        self.cells = []

    def appendRows(self, rows: list[list[str]]) -> None:
        self.cells += [list(row) for row in rows]

    def replaceRow(self, index: int, row: list[str]) -> None:
        self.cells[index] = list(row)


class Comp:
    """The `mapper` COMP: its tables (filled as a reloaded extension finds them), `opexec_targets`, the pars of
    `_report`, and `panel`, whose web link keeps what the pages got."""

    def __init__(self, host: Host):
        self.messages: list[dict[str, Any]] = []
        link = SimpleNamespace(send=self.messages.append)
        self.par = SimpleNamespace(Unbound=SimpleNamespace(val=""), Followedoperator=SimpleNamespace(val=""))
        self.operators: dict[str, Any] = {
            "table_bindings": Table(host.table), "table_state": Table(host.cells),
            "opexec_targets": SimpleNamespace(asType=lambda kind: SimpleNamespace(par=SimpleNamespace(
                op=SimpleNamespace(val="")))),
            "panel": SimpleNamespace(ext=SimpleNamespace(PanelExt=SimpleNamespace(Link=link))),
        }

    def opex(self, name: str) -> Any:
        return self.operators[name]

    def kinds(self) -> list[str]:
        return [message["type"] for message in self.messages]


@pytest.fixture
def desk(monkeypatch: pytest.MonkeyPatch) -> Desk:
    monkeypatch.setattr(surface, "bindControls", lambda *args: None)
    for name in ("tableDAT", "opexecuteDAT"):
        monkeypatch.setattr(__main__, name, object, raising=False)
    return Desk([Row("k1", "noise1:Amp")], noise1={"Amp": 0.5})


def bindings(comp: Comp) -> list[list[str]]:
    return cast("Table", comp.opex("table_bindings")).cells


def test_the_first_bind_and_flush_of_a_new_host_tell_the_pages_also_with_unchanged_tables(desk: Desk) -> None:
    comp = Comp(desk.host)
    tables = CompSurface(cast("COMP", comp), lambda: desk.host)
    paged = desk.map.paged()
    tables.bound(paged, 1)
    tables.shown(desk.host.cells)
    assert comp.kinds() == ["bindings", "state"]
    tables.bound(paged, 1)
    tables.shown(desk.host.cells)
    assert comp.kinds() == ["bindings", "state"]


def test_a_first_fill_that_changes_a_table_leaves_the_telling_to_the_table(desk: Desk) -> None:
    comp = Comp(desk.host)
    comp.operators["table_bindings"], comp.operators["table_state"] = Table([]), Table([])
    tables = CompSurface(cast("COMP", comp), lambda: desk.host)
    tables.bound(desk.map.paged(), 1)
    tables.shown(desk.host.cells)
    assert (comp.kinds(), bindings(comp)) == ([], desk.host.table)
