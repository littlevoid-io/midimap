"""Presets of the `mapper` COMP (`docs/presets.md`): recall, reset and delete as plans, device actions and the pick
of `Preset`. Their application: `recalls.py`; the current preset and the file actions: `library.py`; the folder:
`folder.py`."""
from __future__ import annotations

from collections.abc import Iterable
from types import SimpleNamespace
from typing import TYPE_CHECKING

from littlelib.midi.mapper.comp.captures import capture
from littlelib.midi.mapper.comp.files import collapse, parsedPreset, readPreset
from littlelib.midi.mapper.comp.plans import Plan
from littlelib.midi.mapper.comp.recalls import Recalls
from littlelib.midi.mapper.core.actions import presetName
from littlelib.midi.mapper.core.display import LIVE as LIVE_LABEL
from littlelib.midi.mapper.core.names import LIVE, stepped
from littlelib.midi.mapper.core.pages import pageCount

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.rows import Row

# Device actions that step through the named presets.
STEPS = {"preset.next": 1, "preset.previous": -1}


class Presets(Recalls):
    """`recall`, `reset`, `revert`, `remove`, `act` and `pick` return plans; `Undo.commit` applies them through
    `settle`, so each is one undo step that brings back map, values, the current preset and deleted files."""

    @property
    def menu(self) -> SimpleNamespace:
        """The items of the menu `Preset` (its `menuSource`): the live state, then the names in the folder."""
        return SimpleNamespace(menuNames=[LIVE, *self.names], menuLabels=[f"{LIVE_LABEL} (no preset)", *self.names])

    def start(self) -> None:
        """Lists the folder and reads the files of the stored `Preset`; nothing is recalled. The note before is
        cleared."""
        collapse(self._comp.par.Presetfolder)
        self.note = ""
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
        self.scan()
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
        self.scan()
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
        self.scan()
        if name not in self.names:
            return None
        removed = (name, readPreset(self.path(), name))
        if name != self.current:
            state = self._map.state()
            return Plan("Delete preset", state, state, removed=removed)
        planned = self.recall("", "Delete preset")
        return None if planned is None else planned._replace(removed=removed)

    def _last(self, rows: list[Row]) -> int:
        """The page shown, limited to the last page of `rows` and the auto group."""
        return min(self._map.page(), pageCount(rows + [row for group in self._map.followed.groups() for row in group.rows]))
