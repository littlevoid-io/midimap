"""TouchDesigner side of the state of the `midimap` COMP (`Store` of `core/storage.py`): `table_map`, the pars `Page`,
`Pages`, `Layer`, `Preset`, `Panelmode` and its toggles, and `Selected` of `panel`. Writes set a par only when its value
changes."""
from __future__ import annotations

from typing import TYPE_CHECKING

import midimap.td.base.td as td
import midimap.td.comp.tables as tables
from midimap.td.base.params import setIfChanged

if TYPE_CHECKING:
    from midimap.core.protocol import Mode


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

    @property
    def mode(self) -> Mode:
        return self._comp.par.Panelmode.eval()

    @mode.setter
    def mode(self, mode: Mode) -> None:
        setIfChanged(self._comp.par.Panelmode, "val", mode)

    @property
    def selected(self) -> list[str]:
        return self._panel().par.Selected.eval().split()

    @selected.setter
    def selected(self, controls: list[str]) -> None:
        setIfChanged(self._panel().par.Selected, "val", " ".join(controls))

    def cells(self) -> list[list[str]]:
        return tables.cells(self._table())

    def fill(self, cells: list[list[str]]) -> None:
        tables.fill(self._table(), cells)

    def flag(self, name: str) -> bool:
        return bool(getattr(self._comp.par, name).eval())

    def number(self, name: str) -> int:
        return int(getattr(self._comp.par, name).eval())

    def choice(self, name: str) -> str:
        return str(getattr(self._comp.par, name).eval())

    def _table(self) -> tableDAT:
        return self._comp.opex("table_map").asType(td.tableDAT)

    def _panel(self) -> COMP:
        return self._comp.opex("panel").asType(td.COMP)
