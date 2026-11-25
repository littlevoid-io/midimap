"""TouchDesigner side of the state of the `mapper` COMP (`Store` of `core/storage.py`): `table_map` and the pars `Page`,
`Pages`, `Layer`, `Preset` and its toggles. Writes set a par only when its value changes."""
from __future__ import annotations

import littlelib.midi.mapper.comp.tables as tables
import littlelib.td as td
from littlelib.utils.params.params import setIfChanged


class ParStore:
    def __init__(self, ownerComp: COMP):
        self._comp = ownerComp

    @property
    def page(self) -> int:
        return int(self._comp.par.Page.eval())

    @page.setter
    def page(self, page: int) -> None:
        setIfChanged(self._comp.par.Page, "val", page)

    @property
    def pages(self) -> int:
        return int(self._comp.par.Pages.eval())

    @pages.setter
    def pages(self, pages: int) -> None:
        setIfChanged(self._comp.par.Pages, "val", pages)

    @property
    def layer(self) -> int:
        return int(self._comp.par.Layer.eval())

    @layer.setter
    def layer(self, layer: int) -> None:
        setIfChanged(self._comp.par.Layer, "val", layer)

    @property
    def preset(self) -> str:
        return self._comp.par.Preset.eval()

    @preset.setter
    def preset(self, name: str) -> None:
        setIfChanged(self._comp.par.Preset, "val", name)

    def cells(self) -> list[list[str]]:
        return tables.cells(self._table())

    def fill(self, cells: list[list[str]]) -> None:
        tables.fill(self._table(), cells)

    def flag(self, name: str) -> bool:
        return bool(getattr(self._comp.par, name).eval())

    def _table(self) -> tableDAT:
        return self._comp.opex("table_map").asType(td.tableDAT)
