from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.surface.comp.device import Device
from littlelib.midi.surface.comp.edits import Edits
from littlelib.midi.surface.comp.groups import Groups
from littlelib.midi.surface.comp.mapping import Mapping
from littlelib.midi.surface.comp.pars import buildControls, buildPages
from littlelib.midi.surface.comp.targets import (
    bindControls,
    cells,
    fill,
    read,
    write,
)
from littlelib.midi.surface.core.pages import bindings, missing
from littlelib.midi.surface.core.profile import Control, parseProfile
from littlelib.midi.surface.core.session import Action, Session
from littlelib.midi.surface.core.snapshot import bindingCells, stateCells
from littlelib.midi.surface.drivers.generic import Message, Report, bySource
from littlelib.utils.extensions.little_ext import LittleExt
from littlelib.utils.params.params import setIfChanged

if TYPE_CHECKING:
    from littlelib.midi.surface.core.params import Param


class SurfaceExt(LittleExt):
    """MIDI controller mapped to parameters. `Load` reads the profile and map tables, `Bind` makes one page live,
    and fills `table_bindings` (every page), `Receive` turns device messages into parameter writes, `Flush` sends
    colors, display text and encoder positions and fills `table_state` (the page shown, with values); the screen map
    (`view`) reads both tables. `Map` holds the map; `Edits` plans the edits of its bindings (`assign`, `move`,
    `clear`, `color`) and commits a plan as an undo step; `Groups` plans the edits of its groups (`add`, `move`,
    `sort`, `remove`, `color`) and of the auto group (`restart`, `resort`, `release`).
    The control pars (page `Controls`) are bound to their targets: an edit anywhere reaches `parexec_surface`, which
    flushes. `opexec_targets` binds again after a rename or removal of a target owner; the map rows follow."""

    def __init__(self, ownerComp: COMP):
        super().__init__(ownerComp)
        self._device = Device(ownerComp)
        self.Map = Mapping(ownerComp, self.Bind)
        self.Edits = Edits(ownerComp, self.Map)
        self.Groups = Groups(ownerComp, self.Map)
        self._controls: list[Control] = []
        self._sources: dict[str, Control] = {}
        self._session = Session([])

    def onInitTD(self) -> None:
        self.Load()

    def Build(self) -> None:
        self.ownerComp.currentPage = buildPages(self._params)
        self.Load()

    def Load(self, restart: bool = False) -> None:
        """Reads both tables (an invalid one is reported in `Status` and nothing changes). The device is started when
        it is not ready, its ports changed or `restart` is set; otherwise only the page is bound again."""
        try:
            controls = parseProfile(cells(self._table("table_profile")))
            self.Map.load(controls)
        except ValueError as error:
            setIfChanged(self.ownerComp.par.Status, "val", str(error))
            return
        self._controls, self._sources = controls, bySource(controls)
        buildControls(self._params, controls)
        self._session = Session(controls)
        if self._device.ports() or restart or not self._device.ready:
            # One frame later: the MIDI ports follow `table_device` when they cook.
            run("args[0].Start()", self, delayFrames=1)
            return
        self._device.forget()
        self.Bind()

    def Start(self) -> None:
        """Starts or releases the device (`Active`) and binds the page."""
        self._device.start(self._controls)
        self.Bind()

    def Bind(self) -> None:
        """Makes the page of `Page` live: session bindings, control pars, device title. Fills `table_bindings`."""
        mapping, pars = self.Map, self.ownerComp.par
        if mapping.retarget():
            return
        params = mapping.resolve()
        page = mapping.page()
        pages = max(mapping.pages(), page)
        setIfChanged(pars.Pages, "val", pages)
        setIfChanged(pars.Page, "val", page)
        paged = [bindings(mapping.rows, mapping.auto.groups(), number, params) for number in range(1, pages + 1)]
        fill(self._table("table_bindings"), bindingCells(paged))
        self._session.bind(paged[page - 1])
        bindControls(self.ownerComp, self._controls, paged[page - 1], mapping.targets)
        self._report(params)
        self._device.title(page, pages)
        self.Flush()

    def _report(self, params: dict[str, Param]) -> None:
        """Watches the owners of the targets; fills `Missing` and `Automapped`."""
        mapping, pars = self.Map, self.ownerComp.par
        owners = " ".join(sorted({par.owner.path for par in mapping.targets.values()}))
        setIfChanged(self.ownerComp.opex("opexec_targets").asType(opexecuteDAT).par.op, "val", owners)
        setIfChanged(pars.Missing, "val", " ".join(missing(mapping.rows, params)))
        setIfChanged(pars.Automapped, "val", " ".join(group.key for group in mapping.auto.groups()))

    def Receive(self, message: Message) -> None:
        """One device message (`midiin`). A report that changes readiness binds the page again; control input is
        applied while the device is ready."""
        event = self._device.decode(self._sources, message)
        if isinstance(event, Report):
            if self._device.report(event):
                self.Bind()
            return
        if event is None or not self._device.ready:
            return
        for result in self._session.input(event, self._read):
            if isinstance(result, Action):
                self.Turn(1 if result.name == "page.next" else -1)
            else:
                write(self.Map.targets[result.target], result.value)
        self.Flush()

    def Turn(self, step: int, extend: bool = False) -> None:
        """Changes `Page` by `step`; `parexec_surface` binds the new page. `extend` (the screen map) allows the empty
        page after the last one."""
        page = self.Map.page()
        last = max(self.Map.pages() + extend, page)
        setIfChanged(self.ownerComp.par.Page, "val", min(max(page + step, 1), last))

    def Flush(self) -> None:
        """Sends what changed since the last flush. A removed target binds the page again first."""
        if not all(par.valid for par in self.Map.targets.values()):
            self.Bind()
            return
        states = self._session.states(self._read)
        fill(self._table("table_state"), stateCells(self._controls, states))
        relative = bool(self.ownerComp.par.Relative.eval())
        self._device.show(self._controls, states, [] if relative else self._session.syncs(states))

    def _read(self, target: str) -> float:
        return read(self.Map.targets[target])

    def _table(self, name: str) -> tableDAT:
        return self.ownerComp.opex(name).asType(tableDAT)
