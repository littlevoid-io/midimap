"""The `Surface` of `core/surface.py` on the `mapper` COMP: `table_bindings`, the pars of page `Controls`, the watched
target owners (`opexec_targets`), `Unbound`, `Followedoperator`, `table_state`, the pages of the panel and the end of
the frame."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, cast

import littlelib.midi.mapper.base.td as td
from littlelib.midi.mapper.base.params import setIfChanged
from littlelib.midi.mapper.comp.controls import bindControls
from littlelib.midi.mapper.comp.tables import fill
from littlelib.midi.mapper.core.pages import missing

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.host import Host
    from littlelib.midi.mapper.core.params import Binding
    from littlelib.midi.mapper.core.protocol import ToPage
    from littlelib.midi.mapper.weblink.link import WebLink

BINDINGS, STATE = "table_bindings", "table_state"


class CompSurface:
    """`host` returns the host this COMP runs (`MapperExt.Host`). The tables show what the pages get from the core
    host (`core/tells.py`)."""

    def __init__(self, ownerComp: COMP, host: Callable[[], Host]):
        self._comp = ownerComp
        self._host = host

    def bound(self, pages: list[list[Binding]], page: int) -> None:
        """Watches the owners of the targets and fills `Unbound`, `Followedoperator` and `table_bindings`; the control
        pars are bound to the bindings of the page shown."""
        host = self._host()
        found = cast("dict[str, Par]", host.map.found)
        self._report(host, found)
        fill(self._comp.opex(BINDINGS).asType(td.tableDAT), host.table)
        bindControls(self._comp, host.controls, pages[page - 1], found)

    def _report(self, host: Host, found: dict[str, Par]) -> None:
        """Watches the owners of the targets (`opexec_targets`); fills `Unbound` and `Followedoperator`."""
        mapping, pars = host.map, self._comp.par
        owners = " ".join(sorted({par.owner.path for par in found.values()}))
        setIfChanged(self._comp.opex("opexec_targets").asType(td.opexecuteDAT).par.op, "val", owners)
        setIfChanged(pars.Unbound, "val", " ".join(missing(mapping.all, mapping.params, mapping.controls)))
        setIfChanged(pars.Followedoperator, "val", " ".join(group.key for group in mapping.followed.groups()))

    def shown(self, cells: list[list[str]]) -> None:
        fill(self._comp.opex(STATE).asType(td.tableDAT), cells)

    def send(self, message: ToPage) -> None:
        self._link().send(message)

    def sendPanel(self, message: ToPage) -> None:
        self._link().sendPanel(message)

    def frame(self, call: Callable[[], None]) -> None:
        """At the end of this frame, in wall time: also while the timeline is paused."""
        td.run("args[0]()", call, endFrame=True, delayMilliSeconds=0, wallTime=True)

    def _link(self) -> WebLink:
        """The web link of `panel` (`PanelExt.Link`)."""
        # `panel/panel.py` imports `MapperExt`: an import of `PanelExt` here would be circular.
        return getattr(self._comp.opex("panel").ext, "PanelExt").Link
