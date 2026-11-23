from __future__ import annotations

from littlelib.midi.surface.comp.controls import buildControls
from littlelib.midi.surface.comp.device import Device
from littlelib.midi.surface.comp.edits import Edits
from littlelib.midi.surface.comp.groups import Groups
from littlelib.midi.surface.comp.joins import Joins
from littlelib.midi.surface.comp.mapping import Mapping
from littlelib.midi.surface.comp.pages import Pages
from littlelib.midi.surface.comp.pars import buildPages
from littlelib.midi.surface.comp.pins import Pins
from littlelib.midi.surface.comp.presets import Presets
from littlelib.midi.surface.comp.targets import bindControls, cells, fill, read
from littlelib.midi.surface.comp.undo import Undo
from littlelib.midi.surface.comp.writes import acted, applied
from littlelib.midi.surface.core.display import titleLines
from littlelib.midi.surface.core.events import Action, Input, Write
from littlelib.midi.surface.core.profile import Control, bindable, parseProfile
from littlelib.midi.surface.core.session import Session
from littlelib.midi.surface.core.snapshot import bindingCells
from littlelib.midi.surface.drivers.generic import Message, Report, bySource
from littlelib.utils.extensions.little_ext import LittleExt
from littlelib.utils.params.params import setIfChanged


class SurfaceExt(LittleExt):
    """MIDI controller mapped to parameters (`docs/code.md`). `Load` reads the profile, driver and map tables, `Bind`
    makes one page live and fills `table_bindings`, `Apply` writes values and runs actions, `Flush` sends feedback and
    fills `table_state`. `Map` holds the map; `Edits`, `Groups`, `Pages` and `Pins` plan edits, `Undo` commits them."""

    def __init__(self, ownerComp: COMP):
        super().__init__(ownerComp)
        self._device = Device(ownerComp)
        self.Map = Mapping(ownerComp, self.Bind)
        self.Edits = Edits(ownerComp, self.Map)
        self.Groups = Groups(ownerComp, self.Map)
        self.Pages = Pages(self.Map)
        self.Pins = Pins(self.Map, self.Groups)
        self.Presets = Presets(ownerComp, self.Map, self.Bind, self.Apply, self.Flush)
        self.Undo = Undo(ownerComp, self.Map, self.Presets.settle)
        self._joins = Joins(ownerComp, self.Map)
        self._controls: list[Control] = []
        # Every row of the profile, fixed kinds too: the rows of `table_state`.
        self._profile: list[Control] = []
        self._sources: dict[str, Control] = {}
        self._session = Session([])

    def onInitTD(self) -> None:
        self.Map.collapse()
        self.Load()
        self.Presets.start()

    def Build(self) -> None:
        self.ownerComp.currentPage = buildPages(self._params)
        self.Load()

    def Load(self, restart: bool = False) -> None:
        """Reads the tables (an invalid one: `Status`, no change); starts the device if needed, else binds the page."""
        try:
            profile = parseProfile(cells(self.ownerComp.opex("switch_profile").asType(DAT)))
            settings = self._device.settings()
            controls = bindable(profile)
            self.Map.load(controls)
        except ValueError as error:
            setIfChanged(self.ownerComp.par.Status, "val", str(error))
            return
        self._profile, self._controls, self._sources = profile, controls, bySource(controls)
        buildControls(self._params, controls)
        self._session = Session(controls, physical=self._session.physical)
        if self._device.prepare(settings) or restart or not self._device.ready:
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

    def Reconnect(self) -> None:
        """A device was connected or disconnected (`execute_devices`): the device starts again, keeping the map."""
        self._device.reconnect(self.Load)

    def Bind(self) -> None:
        """Makes the page of `Page` live: session bindings, control pars, then a flush. Fills `table_bindings`."""
        paged, page = self.Map.paged(), self.Map.page()
        self.Presets.bound()
        fill(self.ownerComp.opex("table_bindings").asType(tableDAT), bindingCells(paged))
        self._session.bind(paged[page - 1])
        bindControls(self.ownerComp, self._controls, paged[page - 1], self.Map.targets)
        self.Flush()

    def Receive(self, message: Message) -> None:
        """One device message (`midiin`): a report that changes readiness binds again; input applies while ready."""
        event = self._device.decode(self._sources, message)
        if isinstance(event, Report):
            if self._device.report(event):
                self.Bind()
            return
        if event is not None and self._device.ready:
            self.Apply(self._session.input(event, self._read))

    def Drive(self, control: str, value: float) -> list[str]:
        """A control input from the page (`docs/values.md`): a position 0..1, a button 1 pressed and 0 released. Works
        without a device. Returns the targets skipped."""
        return self.Apply(self._session.drive(Input(control, value), self._read))

    def Apply(self, results: list[Write | Action]) -> list[str]:
        """The one write entry: values in par units to the targets of the current map, actions through `Undo.commit`
        (`docs/values.md`). No undo step for the values; works without a device. Returns the targets skipped."""
        skipped = applied(results, self.Map.targets, lambda name: self.Undo.commit(acted(name, self.Pages, self.Presets)))
        self.Flush()
        return skipped

    def Poll(self) -> None:
        """A tick of `lfo_poll`: follows the selection, binds a changed operator, joins new pars, flushes stale marks."""
        self.Map.poll()
        self.Undo.commit(self._joins.check())
        if self.Presets.marks.stale():
            self.Flush()

    def Flush(self) -> None:
        """Sends what changed since the last flush, the device title too: the current preset and the page. A removed
        target binds the page again first."""
        if not all(par.valid for par in self.Map.targets.values()):
            self.Bind()
            return
        states = self.Presets.marks.lit(self._session.states(self._read))
        fill(self.ownerComp.opex("table_state").asType(tableDAT), self.Presets.marks.cells(self._profile, states))
        title = titleLines(self.Presets.current, self.Map.rows, self.Map.auto.groups(), self.Map.page())
        self._device.show(self._controls, states, [] if self._device.relative() else self._session.syncs(states), title)

    def Save(self) -> None:
        """The project is saved (`execute_save`): the files of the current preset, or of the live state, are written
        where they changed."""
        self.Presets.saveProject()

    def Relight(self) -> None:
        """Sends every LED, display text and position again (an `Ledmin<kind>` par changed)."""
        self._device.forget()
        self.Flush()

    def _read(self, target: str) -> float:
        return read(self.Map.targets[target])
