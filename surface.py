from __future__ import annotations

from littlelib.midi.surface.surface_device import Device
from littlelib.midi.surface.surface_generic import Message, Report, bySource
from littlelib.midi.surface.surface_mapping import Mapping
from littlelib.midi.surface.surface_pages import bindings, missing, pageCount
from littlelib.midi.surface.surface_pars import buildControls, buildPages
from littlelib.midi.surface.surface_profile import Control, parseProfile
from littlelib.midi.surface.surface_session import Action, Session
from littlelib.midi.surface.surface_snapshot import stateCells
from littlelib.midi.surface.surface_targets import (
    bindControls,
    cells,
    fill,
    read,
    write,
)
from littlelib.utils.extensions.little_ext import LittleExt
from littlelib.utils.params.params import setIfChanged

DEVICE_HEADER = ("id", "indevice", "outdevice", "definition", "channel")


class SurfaceExt(LittleExt):
    """MIDI controller mapped to parameters. `Load` reads the profile and map tables, `Bind` makes one page live,
    `Receive` turns device messages into parameter writes, `Flush` sends colors, display text and encoder positions
    and fills `table_state` (read by the screen map, `view`).
    The control pars (page `Controls`) are bound to their targets: an edit anywhere reaches `parexec_surface`, which
    flushes. `opexec_targets` binds again after a rename or removal of a target owner; the map rows follow."""

    def __init__(self, ownerComp: COMP):
        super().__init__(ownerComp)
        self._device = Device(ownerComp)
        self._mapping = Mapping(ownerComp)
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
            self._mapping.load()
        except ValueError as error:
            setIfChanged(self.ownerComp.par.Status, "val", str(error))
            return
        self._controls, self._sources = controls, bySource(controls)
        buildControls(self._params, controls)
        self._session = Session(controls)
        device = ["1", self.ownerComp.par.Inport.eval(), self.ownerComp.par.Outport.eval(), "", "1"]
        moved = fill(self._table("table_device"), [list(DEVICE_HEADER), device])
        if restart or moved or not self._device.ready:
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
        """Makes the page of `Page` live: session bindings, control pars, watched owners, device title."""
        if self._mapping.follow():
            return
        params = self._mapping.resolve()
        rows, targets = self._mapping.rows, self._mapping.targets
        page = self._page()
        pages = max(pageCount(rows), page)
        setIfChanged(self.ownerComp.par.Pages, "val", pages)
        setIfChanged(self.ownerComp.par.Page, "val", page)
        live = bindings(rows, [], page, params)
        self._session.bind(live)
        bindControls(self.ownerComp, self._controls, live, targets)
        owners = " ".join(sorted({par.owner.path for par in targets.values()}))
        setIfChanged(self.ownerComp.opex("opexec_targets").asType(opexecuteDAT).par.op, "val", owners)
        setIfChanged(self.ownerComp.par.Missing, "val", " ".join(missing(rows, params)))
        self._device.title(page, pages)
        self.Flush()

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
                write(self._mapping.targets[result.target], result.value)
        self.Flush()

    def Turn(self, step: int, extend: bool = False) -> None:
        """Changes `Page` by `step`; `parexec_surface` binds the new page. `extend` (the screen map) allows the empty
        page after the last one."""
        page = self._page()
        last = max(pageCount(self._mapping.rows) + extend, page)
        setIfChanged(self.ownerComp.par.Page, "val", min(max(page + step, 1), last))

    def Assign(self, control: str, pars: list[Par]) -> None:
        """Binds `pars` on the current page to `control` and the controls of its kind after it (drop on the map)."""
        self._mapping.assign(self._controls, control, pars, self._page())

    def Clear(self, control: str) -> None:
        """Removes the live rows of `control` on the current page."""
        self._mapping.clear(control, self._page())

    def Flush(self) -> None:
        """Sends what changed since the last flush. A removed target binds the page again first."""
        if not all(par.valid for par in self._mapping.targets.values()):
            self.Bind()
            return
        states = self._session.states(self._read)
        fill(self._table("table_state"), stateCells(self._controls, states))
        relative = bool(self.ownerComp.par.Relative.eval())
        self._device.show(self._controls, states, [] if relative else self._session.syncs(states))

    def _page(self) -> int:
        """`Page`, from 1 to the empty page after the last one."""
        return min(max(int(self.ownerComp.par.Page.eval()), 1), pageCount(self._mapping.rows) + 1)

    def _read(self, target: str) -> float:
        return read(self._mapping.targets[target])

    def _table(self, name: str) -> tableDAT:
        return self.ownerComp.opex(name).asType(tableDAT)
