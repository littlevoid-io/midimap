from __future__ import annotations

from littlelib.midi.surface.surface_device import Device
from littlelib.midi.surface.surface_generic import Message, Report, bySource
from littlelib.midi.surface.surface_pages import bindings, missing, pageCount
from littlelib.midi.surface.surface_pars import buildControls, buildPages
from littlelib.midi.surface.surface_profile import Control, parseProfile
from littlelib.midi.surface.surface_rows import (
    Row,
    isAction,
    parseMap,
    toCells,
)
from littlelib.midi.surface.surface_session import Action, Session
from littlelib.midi.surface.surface_targets import (
    address,
    bindControls,
    cells,
    describe,
    fill,
    find,
    read,
    write,
)
from littlelib.utils.extensions.little_ext import LittleExt
from littlelib.utils.params.params import setIfChanged

DEVICE_HEADER = ("id", "indevice", "outdevice", "definition", "channel")


class SurfaceExt(LittleExt):
    """MIDI controller mapped to parameters. `Load` reads the profile and map tables, `Bind` makes one page live,
    `Receive` turns device messages into parameter writes, `Flush` sends colors, display text and encoder positions.
    The control pars (page `Controls`) are bound to their targets: an edit anywhere reaches `parexec_surface`, which
    flushes. `opexec_targets` binds again after a rename or removal of a target owner; the map rows follow."""

    def __init__(self, ownerComp: COMP):
        super().__init__(ownerComp)
        self._device = Device(ownerComp)
        self._controls: list[Control] = []
        self._sources: dict[str, Control] = {}
        self._rows: list[Row] = []
        self._session = Session([])
        self._targets: dict[str, Par] = {}

    def onInitTD(self) -> None:
        self.Load()

    def Build(self) -> None:
        self.ownerComp.currentPage = buildPages(self._params)
        self.Load()

    def Load(self, restart: bool = False) -> None:
        """Reads both tables (an invalid one is reported in `Status` and nothing changes). The device is started when
        it is not ready, its ports changed or `restart` is set; otherwise only the page is bound again."""
        try:
            controls = parseProfile(self._cells("table_profile"))
            self._rows = parseMap(self._cells("table_map"))
        except ValueError as error:
            setIfChanged(self.ownerComp.par.Status, "val", str(error))
            return
        self._controls, self._sources = controls, bySource(controls)
        buildControls(self._params, controls)
        self._session = Session(controls)
        device = ["1", self.ownerComp.par.Inport.eval(), self.ownerComp.par.Outport.eval(), "", "1"]
        moved = self._fill("table_device", [list(DEVICE_HEADER), device])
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
        root = self._root()
        if self._follow(root):
            return
        names = {row.target for row in self._rows if not isAction(row.target)}
        self._targets = {name: par for name in names if (par := find(root, name)) is not None}
        params = {name: param for name, par in self._targets.items() if (param := describe(name, par)) is not None}
        pages = pageCount(self._rows)
        page = min(max(int(self.ownerComp.par.Page.eval()), 1), pages)
        setIfChanged(self.ownerComp.par.Page, "val", page)
        live = bindings(self._rows, [], page, params)
        self._session.bind(live)
        bindControls(self.ownerComp, self._controls, live, self._targets)
        owners = " ".join(sorted({par.owner.path for par in self._targets.values()}))
        setIfChanged(self.ownerComp.opex("opexec_targets").asType(opexecuteDAT).par.op, "val", owners)
        setIfChanged(self.ownerComp.par.Missing, "val", " ".join(missing(self._rows, params)))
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
                write(self._targets[result.target], result.value)
        self.Flush()

    def Turn(self, step: int) -> None:
        """Changes `Page` by `step`; `parexec_surface` binds the new page."""
        page = min(max(int(self.ownerComp.par.Page.eval()) + step, 1), pageCount(self._rows))
        setIfChanged(self.ownerComp.par.Page, "val", page)

    def Flush(self) -> None:
        """Sends what changed since the last flush. A removed target binds the page again first."""
        if not all(par.valid for par in self._targets.values()):
            self.Bind()
            return
        states = self._session.states(self._read)
        relative = bool(self.ownerComp.par.Relative.eval())
        self._device.show(self._controls, states, [] if relative else self._session.syncs(states))

    def _follow(self, root: COMP) -> bool:
        """Rewrites the rows of targets whose par was renamed or moved with its owner. True when the map table
        changed: `datexec_tables` then loads and binds again."""
        moved = {name: address(root, par) for name, par in self._targets.items() if par.valid}
        rows = [row._replace(target=moved.get(row.target, row.target)) for row in self._rows]
        return rows != self._rows and self._fill("table_map", toCells(rows))

    def _read(self, target: str) -> float:
        return read(self._targets[target])

    def _root(self) -> COMP:
        root = self.ownerComp.par.Root.eval()
        return (self.ownerComp.parent() if root is None else root).asType(COMP)

    def _fill(self, path: str, rows: list[list[str]]) -> bool:
        return fill(self.ownerComp.opex(path).asType(tableDAT), rows)

    def _cells(self, path: str) -> list[list[str]]:
        return cells(self.ownerComp.opex(path).asType(tableDAT))
