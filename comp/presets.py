"""Presets of the `surface` COMP (`docs/presets.md`): recall, reset and delete as plans and their application, device
actions and the pick of `Preset`. The current preset and the file actions: `library.py`; the folder: `folder.py`."""
from __future__ import annotations

from collections.abc import Callable, Iterable
from types import SimpleNamespace
from typing import TYPE_CHECKING

from littlelib.midi.surface.comp.captures import capture
from littlelib.midi.surface.comp.files import collapse, parsedPreset, readPreset
from littlelib.midi.surface.comp.library import Library
from littlelib.midi.surface.comp.plans import Plan
from littlelib.midi.surface.core.display import LIVE as LIVE_LABEL
from littlelib.midi.surface.core.names import LIVE, stepped
from littlelib.midi.surface.core.pages import pageCount
from littlelib.midi.surface.core.presets import writes
from littlelib.midi.surface.core.rows import presetName

if TYPE_CHECKING:
    from littlelib.midi.surface.comp.mapping import Mapping, State
    from littlelib.midi.surface.core.events import Action, Write
    from littlelib.midi.surface.core.rows import Row

Apply = Callable[[list["Write | Action"]], list[str]]
# Device actions that step through the named presets.
STEPS = {"preset.next": 1, "preset.previous": -1}


class Presets(Library):
    """`recall`, `reset`, `revert`, `remove`, `act` and `pick` return plans; `Undo.commit` applies them through
    `settle`, so each is one undo step that brings back map, values, the current preset and deleted files."""

    def __init__(self, ownerComp: COMP, mapping: Mapping, bind: Callable[[], None], apply: Apply,
                 flush: Callable[[], None]):
        super().__init__(ownerComp, mapping, flush)
        self._bind, self._apply = bind, apply

    @property
    def menu(self) -> SimpleNamespace:
        """The items of the menu `Preset` (its `menuSource`): the live state, then the names in the folder."""
        return SimpleNamespace(menuNames=[LIVE, *self.names], menuLabels=[LIVE_LABEL, *self.names])

    def start(self) -> None:
        """Lists the folder and reads the files of the stored `Preset`; nothing is recalled."""
        collapse(self._comp.par.Presetfolder)
        self._load(self._comp.par.Preset.eval())
        self._flush()

    def pick(self, name: str) -> Plan | None:
        """`Preset` was set (a pick of its menu): a recall of another preset; empty or the live item: the live state."""
        name = "" if name.casefold() == LIVE else name
        return None if name == self.current else self.recall(name)

    def act(self, action: str) -> Plan | None:
        """A device action: `preset.next`, `preset.previous` recall the next or previous named preset (from the live
        state the first or the last), `preset.<name>` the preset `name`, `preset.reset` the current one. `preset.new`
        and `preset.save` are file actions (`create`, `save`): no plan."""
        self._list()
        own = {"preset.new": self.create, "preset.save": self.save, "preset.reset": self.reset}.get(action)
        if own is not None:
            return own()
        step = STEPS.get(action)
        name = presetName(action) if step is None else stepped(self.names, self.current, step)
        return self.recall(name) if name else None

    def recall(self, name: str, title: str = "Recall preset") -> Plan | None:
        """The plan of a recall: the map rows of `name` (empty: the live state; a missing map file: the rows stay),
        then its values; `name` becomes current. The auto group stays; the page shown is limited to the last page.
        None, with a note, when `name` has no files or one is invalid."""
        self._list()
        if name and name not in self.names:
            self.note = f"No preset {name}"
            return None
        try:
            rows, values = parsedPreset(self.path(), name or LIVE)
        except (OSError, ValueError) as error:
            self.note = f"Preset {name or LIVE_LABEL}: {error}"
            return None
        before = self._map.state()
        after = before if rows is None else (rows, before[1])
        old = capture(self._map, [*self._parameters(), *values], {})
        return Plan(title, before, after, self._last(after[0]), values=(old, values), preset=(self.current, name))

    def reset(self) -> Plan | None:
        """The plan of a recall of the current preset: map and values. None in the live state."""
        return self.recall(self.current, "Reset preset") if self.current else None

    def revert(self, targets: Iterable[str]) -> Plan | None:
        """A plan that resets `targets` (a control, the selection, a group) to the current preset; None without one."""
        wanted = [target for target in dict.fromkeys(targets) if target in self._values]
        if not wanted:
            return None
        state = self._map.state()
        after = {target: self._values[target] for target in wanted}
        return Plan("Reset values", state, state, values=(capture(self._map, wanted, {}), after))

    def remove(self, name: str) -> Plan | None:
        """The plan of a delete of the preset `name`: both files go at once, an undo writes them back. The current
        preset returns to the live state, recalled in the same step. None for a name without files."""
        self._list()
        if name not in self.names:
            return None
        removed = (name, readPreset(self.path(), name))
        if name != self.current:
            state = self._map.state()
            return Plan("Delete preset", state, state, removed=removed)
        planned = self.recall("", "Delete preset")
        return None if planned is None else planned._replace(removed=removed)

    def settle(self, planned: Plan, forward: bool) -> None:
        """Applies a plan with values or a deleted preset, or its undo (`forward` False): files first, then values."""
        if not self._map.live():
            return
        if planned.removed is not None:
            self._drop(planned.removed, restore=not forward)
        if planned.values is None:
            self._flush()
            return
        preset = None if planned.preset is None else planned.preset[forward]
        self._recalled(planned.after if forward else planned.before, planned.values[forward], preset)

    def bound(self) -> None:
        """After a bind (`SurfaceExt.Bind`): the renames it followed reach the preset files; the map is compared."""
        if self.current in self.retarget(self._map.renames):
            self._load(self.current)
        self.marks.compare()

    def _recalled(self, state: State, values: dict[str, str], preset: str | None) -> None:
        """The values first, for targets only the map before binds; then the map, bound at once; then the values again,
        as `Apply` writes targets of the bound map only. `preset` (None: it stays) becomes current, and the values
        skipped its recall warnings. Leaving the live state for a named preset writes the live state first."""
        self.note = self.note if preset is None else ""
        if preset and not self.current:
            self._write(LIVE, {})
        self._apply([*writes(values)])
        self._map.apply(state)
        self._bind()
        if preset is not None:
            self._choose(preset)
        skipped = self._apply([*writes(values)])
        if preset is not None:
            self.marks.recalled(skipped)
            if skipped:
                self.note = f"Preset {preset or LIVE_LABEL}: skipped {' '.join(skipped)}"
            self._flush()

    def _last(self, rows: list[Row]) -> int:
        """The page shown, limited to the last page of `rows` and the auto group."""
        return min(self._map.page(), pageCount(rows + [row for group in self._map.auto.groups() for row in group.rows]))
