"""Presets of the `surface` COMP (`docs/presets.md`): recall and reset as plans and their application, device actions,
the pick of `Preset`, the project save and the rename pass. The folder and the file actions: `library.py`."""
from __future__ import annotations

from collections.abc import Callable, Iterable
from types import SimpleNamespace
from typing import TYPE_CHECKING

from littlelib.midi.surface.comp.captures import capture
from littlelib.midi.surface.comp.files import collapse, parsedPreset, renamePreset
from littlelib.midi.surface.comp.library import Library
from littlelib.midi.surface.comp.plans import Plan
from littlelib.midi.surface.core.names import freeName, nameNote, stepped
from littlelib.midi.surface.core.pages import pageCount
from littlelib.midi.surface.core.presets import writes
from littlelib.midi.surface.core.rows import presetName

if TYPE_CHECKING:
    from littlelib.midi.surface.comp.mapping import Mapping, State
    from littlelib.midi.surface.core.events import Action, Write
    from littlelib.midi.surface.core.rows import Row

Apply = Callable[[list["Write | Action"]], list[str]]
# Device actions that step through the presets by name.
STEPS = {"preset.next": 1, "preset.previous": -1}
# The preset a project save creates while none is current.
DEFAULT = "default"


class Presets(Library):
    """`recall`, `reset`, `revert`, `act` and `pick` return plans; `Undo.commit` applies them through `settle`, so a
    recall and a reset are one undo step each that brings back map, values and the current preset."""

    def __init__(self, ownerComp: COMP, mapping: Mapping, bind: Callable[[], None], apply: Apply,
                 flush: Callable[[], None]):
        super().__init__(ownerComp, mapping, flush)
        self._bind, self._apply = bind, apply

    @property
    def menu(self) -> SimpleNamespace:
        """The items of the menu `Preset` (its `menuSource`): the names in the folder."""
        return SimpleNamespace(menuNames=self.names, menuLabels=self.names)

    def start(self) -> None:
        """Lists the folder and reads the files of the stored `Preset`; nothing is recalled."""
        collapse(self._comp.par.Presetfolder)
        self._load(self._comp.par.Preset.eval())
        self._flush()

    def pick(self, name: str) -> Plan | None:
        """`Preset` was set (a pick of its menu): a recall of another preset."""
        return None if name == self.current else self.recall(name)

    def act(self, action: str) -> Plan | None:
        """A device action: `preset.next`, `preset.previous` recall the next or previous preset by name,
        `preset.<name>` the preset `name`."""
        self._list()
        step = STEPS.get(action)
        name = presetName(action) if step is None else stepped(self.names, self.current, step)
        return self.recall(name) if name else None

    def recall(self, name: str, title: str = "Recall preset") -> Plan | None:
        """The plan of a recall: the map rows of `name` (a missing map file: the rows stay), then its values; `name`
        becomes current. The auto group stays; the page shown is limited to the last page. None, with a note, when
        `name` has no files or one is invalid."""
        self._list()
        folder = self.path()
        if folder is None or name not in self.names:
            self.note = f"No preset {name}"
            return None
        try:
            rows, values = parsedPreset(folder, name)
        except (OSError, ValueError) as error:
            self.note = f"Preset {name}: {error}"
            return None
        before = self._map.state()
        after = before if rows is None else (rows, before[1])
        old = capture(self._map, [*self._parameters(), *values], {})
        return Plan(title, before, after, self._last(after[0]), values=(old, values), preset=(self.current, name))

    def reset(self) -> Plan | None:
        """The plan of a recall of the current preset: map and values."""
        return self.recall(self.current, "Reset preset") if self.current else None

    def revert(self, targets: Iterable[str]) -> Plan | None:
        """The plan of a reset of `targets` (of a control, the selection or a group): their values go back to those of
        the current preset. None without a target that has one."""
        wanted = [target for target in dict.fromkeys(targets) if target in self._values]
        if not wanted:
            return None
        state = self._map.state()
        after = {target: self._values[target] for target in wanted}
        return Plan("Reset values", state, state, values=(capture(self._map, wanted, {}), after))

    def settle(self, state: State, values: dict[str, str], preset: str | None) -> None:
        """Applies a recall, a reset or their undo (`Undo.commit`): the values first, for targets only the map before
        binds; then the map, bound at once; then the values again, as `Apply` writes targets of the bound map only.
        `preset` (None: it stays) becomes current, and the values skipped its recall warnings."""
        if not self._map.live():
            return
        self._apply([*writes(values)])
        self._map.apply(state)
        self._bind()
        if preset is not None:
            self._choose(preset)
        skipped = self._apply([*writes(values)])
        if preset is not None:
            self.marks.recalled(skipped)
            self.note = f"Preset {preset or 'none'}: skipped {' '.join(skipped)}" if skipped else ""
            self._flush()

    def bound(self) -> None:
        """After a bind (`SurfaceExt.Bind`): renames the live map followed reach the preset files, and the map is
        compared with the preset's map."""
        self.retarget(self._map.renames)
        self.marks.compare()

    def retarget(self, pairs: dict[str, str]) -> None:
        """Applies the renames (old to new) the live map followed to both files of every preset in the folder
        (`docs/renames.md`). A preset with a collision or an invalid file is skipped and stays unchanged."""
        folder = self.path()
        if folder is None or not pairs:
            return
        self._list()
        changed, skipped = [], []
        for name in self.names:
            try:
                if renamePreset(folder, name, pairs):
                    changed.append(name)
            except (OSError, ValueError):
                skipped.append(name)
        if self.current in changed:
            self._load(self.current)
        if changed or skipped:
            skips = f"; skipped {', '.join(skipped)}" if skipped else ""
            self.note = f"Renamed {len(pairs)} targets in {len(changed)} presets{skips}"

    def saveProject(self) -> None:
        """A project save (`SurfaceExt.Save`): the current preset's files where their text changed; without one the
        surface becomes the preset `default` (`preset<n>` when taken). An `OSError` goes to the note."""
        self._list()
        folder = self.path()
        if folder is not None:
            name = self.current or (freeName(self.names) if nameNote(DEFAULT, self.names) else DEFAULT)
            self._keep(folder, name, self._values if self.current else {})

    def _last(self, rows: list[Row]) -> int:
        """The page shown, limited to the last page of `rows` and the auto group."""
        auto = [row for group in self._map.auto.groups() for row in group.rows]
        return min(self._map.page(), pageCount(rows + auto))
