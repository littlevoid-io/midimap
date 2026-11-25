"""The parts of `MapperExt` and its live path: the page shown bound, input applied to the targets, feedback sent.
Loading and the device lifecycle: `mapper.py`."""
from __future__ import annotations

from typing import cast

import littlelib.td as td
from littlelib.midi.mapper.comp.clipboard import Clipboard
from littlelib.midi.mapper.comp.controls import bindControls
from littlelib.midi.mapper.comp.files import FolderFiles, presetFolder
from littlelib.midi.mapper.comp.hardware import Hardware
from littlelib.midi.mapper.comp.owners import NetworkOwners
from littlelib.midi.mapper.comp.store import ParStore
from littlelib.midi.mapper.comp.tables import fill
from littlelib.midi.mapper.comp.targets import ParTargets
from littlelib.midi.mapper.comp.undo import UndoStack
from littlelib.midi.mapper.comp.writes import acted, applied
from littlelib.midi.mapper.core.display import titleLines
from littlelib.midi.mapper.core.editing import Edits
from littlelib.midi.mapper.core.events import Input, Result
from littlelib.midi.mapper.core.groups import Groups
from littlelib.midi.mapper.core.joins import Joins
from littlelib.midi.mapper.core.mapping import Mapping
from littlelib.midi.mapper.core.pages import missing
from littlelib.midi.mapper.core.paging import Pages
from littlelib.midi.mapper.core.pinning import Pins
from littlelib.midi.mapper.core.presetplans import Presets
from littlelib.midi.mapper.core.snapshot import bindingCells
from littlelib.midi.mapper.core.undo import Undo
from littlelib.midi.mapper.drivers.generic import Message, Report
from littlelib.utils.extensions.little_ext import LittleExt
from littlelib.utils.params.params import setIfChanged


class Binder(LittleExt):
    """`Bind` makes one page live and fills `table_bindings`, `Apply` writes values and runs actions, `Flush` sends
    feedback and fills `table_state`. `Map` holds the map; `Edits`, `Groups`, `Pages`, `Pins` and `Clipboard` plan
    edits, `Undo` commits them. The ports of `core` (`docs/ports.md`) on this COMP: `ParStore`, `ParTargets`,
    `NetworkOwners`, `FolderFiles`, `UndoStack`."""

    def __init__(self, ownerComp: COMP):
        super().__init__(ownerComp)
        self._hardware = Hardware(ownerComp, self._params)
        targets = ParTargets(ownerComp)
        self.Map = Mapping(ParStore(ownerComp), targets, NetworkOwners(ownerComp, targets), self.Bind,
                           lambda: self._hardware.session.holds)
        # The layer shown at the last bind, and whether the Shift bindings were live.
        self._lens = (1, False)
        # The pars of the targets of held buttons: a release writes there, also once the map dropped the target.
        self._pressed: dict[str, object] = {}
        self.Edits = Edits(self.Map)
        self.Groups = Groups(self.Map)
        self.Pages = Pages(self.Map)
        self.Pins = Pins(self.Map, self.Groups)
        self.Presets = Presets(self.Map, FolderFiles(lambda: presetFolder(ownerComp)), self.Apply, self.Flush)
        self.Undo = Undo(self.Map, UndoStack(ownerComp, self), self.Presets.settle, self._send)
        self.Clipboard = Clipboard(self.Map)
        self._joins = Joins(self.Map)

    def Bind(self) -> None:
        """Makes the page of `Page` live on the layer shown: session bindings, control pars, then a flush. Fills
        `table_bindings`."""
        known = self._pressed | self.Map.found
        self._pressed = {name: known[name] for name in self._hardware.session.down() if name in known}
        paged, page = self.Map.paged(), self.Map.page()
        self._report()
        self._lens = (self.Map.layer(), self.Map.shifted())
        self.Presets.bound()
        fill(self.ownerComp.opex("table_bindings").asType(td.tableDAT), bindingCells(paged))
        self._hardware.session.bind(paged[page - 1])
        bindControls(self.ownerComp, self._hardware.controls, paged[page - 1], cast("dict[str, Par]", self.Map.found))
        self._show()

    def _report(self) -> None:
        """Watches the owners of the targets (`opexec_targets`); fills `Unbound` and `Followedoperator`."""
        mapping, pars = self.Map, self.ownerComp.par
        owners = " ".join(sorted({cast("Par", par).owner.path for par in mapping.found.values()}))
        setIfChanged(self.ownerComp.opex("opexec_targets").asType(td.opexecuteDAT).par.op, "val", owners)
        setIfChanged(pars.Unbound, "val", " ".join(missing(mapping.all, mapping.params, mapping.controls)))
        setIfChanged(pars.Followedoperator, "val", " ".join(group.key for group in mapping.followed.groups()))

    def Receive(self, message: Message) -> None:
        """One device message (`midiin`): a report that changes readiness binds again; input applies while ready."""
        event, device = self._hardware.decode(message), self._hardware.device
        if isinstance(event, Report):
            if device.report(event):
                self.Bind()
            return
        if event is not None and device.ready:
            self.Apply(self._hardware.session.input(event, self._read))

    def Drive(self, control: str, value: float) -> list[str]:
        """A control input from the page (`docs/values.md`): a position 0..1, a button 1 pressed and 0 released. Works
        without a device. Returns the targets skipped."""
        return self.Apply(self._hardware.session.drive(Input(control, value), self._read))

    def Apply(self, results: list[Result]) -> list[str]:
        """The one write entry: values in par units to the targets of the current map, actions through `Undo.commit`
        (`docs/values.md`). No undo step for the values and the layer steps; works without a device. Returns the
        targets skipped."""
        skipped = applied(results, self._pressed | self.Map.found, self.Map.targets, self._act)
        self.Flush()
        return skipped

    def Poll(self) -> None:
        """A tick of `lfo_poll`: follows the selection, binds a changed operator, joins new pars, flushes stale marks."""
        self.Map.poll(self.ownerComp.opex("panel").par.Selected.eval().split())
        self.Undo.commit(self._joins.check())
        if self.Presets.marks.stale():
            self.Flush()

    def Flush(self) -> None:
        """Sends what changed since the last flush, the device title too: the current preset, the layer and the page.
        A removed, renamed or moved target binds the page again instead; another layer shown or Shift bindings live
        or not (a hold, a step, a pick) too, and then the panel gets the state."""
        layered = (self.Map.layer(), self.Map.shifted()) != self._lens
        if self.Map.moved() or layered:
            self.Bind()
            if layered:
                self._panel()
            return
        self._show()

    def _show(self) -> None:
        states = self.Presets.marks.lit(self._hardware.session.states(self._read))
        cells = self.Presets.marks.cells(self._hardware.profile, states)
        fill(self.ownerComp.opex("table_state").asType(td.tableDAT), cells)
        groups = self.Map.followed.groups()
        self._hardware.show(states, titleLines(self.Presets.current, self.Map.all, groups, self.Map.page(), *self._lens))

    def _act(self, name: str) -> None:
        self.Undo.commit(acted(name, self.Pages, self.Presets, self.Map))

    def _send(self) -> None:
        """Sends the state to the panel while its preset fields are unsent (`Library.unsent`): an undo of a delete of
        a preset that is not current changes the folder only."""
        if self.Presets.unsent():
            self._panel()

    def _panel(self) -> None:
        """Sends the state to the panel."""
        # `panel/panel.py` imports `MapperExt`: an import of `PanelExt` here would be circular.
        getattr(self.ownerComp.opex("panel").ext, "PanelExt").Send()

    def _read(self, target: str) -> float:
        return self.Map.targets.read(self.Map.found[target])
