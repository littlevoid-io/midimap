"""The map of the `surface` COMP: `table_map`, its rows, the pars they name, and the edits (drop, clear).
An edit writes the table; `datexec_tables` then loads and binds again."""
from __future__ import annotations

from typing import TYPE_CHECKING

import littlelib.td as td
from littlelib.midi.surface.surface_edit import assign, clear
from littlelib.midi.surface.surface_rows import Row, isAction, parseMap, toCells
from littlelib.midi.surface.surface_targets import address, cells, describe, fill, find

if TYPE_CHECKING:
    from littlelib.midi.surface.surface_params import Param
    from littlelib.midi.surface.surface_profile import Control


class Mapping:
    def __init__(self, ownerComp: COMP):
        self._comp = ownerComp
        self.rows: list[Row] = []
        # Par of every parameter target of the rows that is found below `Root`.
        self.targets: dict[str, Par] = {}

    def load(self) -> None:
        """Reads `table_map`; raises ValueError on an invalid table."""
        self.rows = parseMap(cells(self._table()))

    def follow(self) -> bool:
        """Rewrites the rows of targets whose par was renamed or moved with its owner. True when the table changed."""
        root = self.root()
        moved = {name: address(root, par) for name, par in self.targets.items() if par.valid}
        return self._write([row._replace(target=moved.get(row.target, row.target)) for row in self.rows])

    def resolve(self) -> dict[str, Param]:
        """Finds the target pars; returns what the mapping needs to know of each."""
        root = self.root()
        names = {row.target for row in self.rows if not isAction(row.target)}
        self.targets = {name: par for name in names if (par := find(root, name)) is not None}
        return {name: param for name, par in self.targets.items() if (param := describe(name, par)) is not None}

    def assign(self, controls: list[Control], start: str, pars: list[Par], page: int) -> bool:
        """Binds `pars` on `page` to `start` and the controls of its kind after it. Pars without a number are left
        out. True when the table changed."""
        root = self.root()
        targets = [address(root, par) for par in pars if describe("", par) is not None]
        return self._write(assign(self.rows, controls, start, targets, page))

    def clear(self, control: str, page: int) -> bool:
        """Removes the live rows of `control` on `page`. True when the table changed."""
        return self._write(clear(self.rows, control, page))

    def root(self) -> COMP:
        root = self._comp.par.Root.eval()
        return (self._comp.parent() if root is None else root).asType(td.COMP)

    def _table(self) -> tableDAT:
        return self._comp.opex("table_map").asType(td.tableDAT)

    def _write(self, rows: list[Row]) -> bool:
        return rows != self.rows and fill(self._table(), toCells(rows))
