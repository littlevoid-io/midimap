from __future__ import annotations

from littlelib.midi.surface.comp.device import Device
from littlelib.midi.surface.comp.edits import Edits
from littlelib.midi.surface.comp.groups import Groups
from littlelib.midi.surface.comp.joins import Joins
from littlelib.midi.surface.comp.mapping import Mapping
from littlelib.midi.surface.comp.pages import Pages
from littlelib.midi.surface.comp.pars import buildControls, buildPages
from littlelib.midi.surface.comp.pins import Pins
from littlelib.midi.surface.comp.targets import (
    bindControls,
    cells,
    fill,
    read,
    write,
)
from littlelib.midi.surface.core.events import Action
from littlelib.midi.surface.core.pages import bindings, pageNote
from littlelib.midi.surface.core.profile import Control, bindable, parseProfile
from littlelib.midi.surface.core.session import Session
from littlelib.midi.surface.core.snapshot import bindingCells, stateCells
from littlelib.midi.surface.drivers.generic import Message, Report, bySource
from littlelib.utils.extensions.little_ext import LittleExt
from littlelib.utils.params.params import setIfChanged


class SurfaceExt(LittleExt):
    """MIDI controller mapped to parameters. `Load` reads the profile and map tables, `Bind` makes one page live,
    and fills `table_bindings` (every page), `Receive` turns device messages into parameter writes, `Flush` sends
    colors, display text and encoder positions and fills `table_state` (the page shown, with values); the screen map
    (`view`) reads both tables. `Map` holds the map; `Edits` plans the edits of its bindings (`assign`, `move`,
    `clear`, `color`) and commits a plan as an undo step; `Groups` plans the edits of its groups (`add`, `move`,
    `sort`, `remove`, `color`) and of the auto group (`restart`, `resort`, `release`); `Pages` turns, adds and
    removes pages; `Pins` pins and unpins bindings and groups.
    The control pars (page `Controls`) are bound to their targets: an edit anywhere reaches `parexec_surface`, which
    flushes. `opexec_targets` binds again after a rename or removal of a target owner; the map rows follow."""

    def __init__(self, ownerComp: COMP):
        super().__init__(ownerComp)
        self._device = Device(ownerComp)
        self.Map = Mapping(ownerComp, self.Bind)
        self.Edits = Edits(ownerComp, self.Map)
        self.Groups = Groups(ownerComp, self.Map)
        self.Pages = Pages(self.Map)
        self.Pins = Pins(self.Map, self.Groups)
        self._joins = Joins(ownerComp, self.Map)
        self._controls: list[Control] = []
        # Every row of the profile, fixed kinds too: the rows of `table_state`.
        self._profile: list[Control] = []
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
            profile = parseProfile(cells(self._table("table_profile")))
            controls = bindable(profile)
            self.Map.load(controls)
        except ValueError as error:
            setIfChanged(self.ownerComp.par.Status, "val", str(error))
            return
        self._profile, self._controls, self._sources = profile, controls, bySource(controls)
        buildControls(self._params, controls)
        self._session = Session(controls, physical=self._session.physical)
        if self._device.ports() or restart or not self._device.ready:
            # One frame later: the MIDI ports follow `table_device` when they cook.
            run("args[0].Start()", self, delayFrames=1)
            return
        self._device.forget()
        self.Bind()

    def DeviceName(self) -> str:
        """The name of the device, for the screen map."""
        return self._device.name()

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
        self.Map.report(params)
        self._device.title(page, pages, pageNote(mapping.rows, mapping.auto.groups(), page))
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
                self.Edits.commit(self.Pages.act(result.name))
            else:
                write(self.Map.targets[result.target], result.value)
        self.Flush()

    def Poll(self) -> None:
        """A tick of `lfo_poll`, 4 per second (TouchDesigner has no event for these): follows the selection of the
        network editor, binds again when the auto-mapped operator changed its pars, and adds the pars an operator
        with a group got to its group."""
        self.Map.poll()
        self.Edits.commit(self._joins.check())

    def Flush(self) -> None:
        """Sends what changed since the last flush. A removed target binds the page again first."""
        if not all(par.valid for par in self.Map.targets.values()):
            self.Bind()
            return
        states = self._session.states(self._read)
        fill(self._table("table_state"), stateCells(self._profile, states))
        relative = bool(self.ownerComp.par.Relative.eval())
        self._device.show(self._controls, states, [] if relative else self._session.syncs(states))

    def Relight(self) -> None:
        """Sends every LED, display text and position again (an `Ledmin<kind>` par changed)."""
        self._device.forget()
        self.Flush()

    def _read(self, target: str) -> float:
        return read(self.Map.targets[target])

    def _table(self, name: str) -> tableDAT:
        return self.ownerComp.opex(name).asType(tableDAT)
