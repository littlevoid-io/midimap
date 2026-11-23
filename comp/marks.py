"""Marks of the current preset on the `mapper` COMP (`docs/presets.md`): values that differ from it, a map that
differs, recall warnings and lit preset buttons. A flush reads target values only, no file. The par `Changemarks` off hides
the change marks (`changed`, `differs`, lit `preset.save` and `preset.reset`); recall warnings stay."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.mapper.comp.targets import read, writable
from littlelib.midi.mapper.core.marks import (
    changedTargets,
    kept,
    lighted,
    missed,
    sameRows,
    warned,
)
from littlelib.midi.mapper.core.pages import layered
from littlelib.midi.mapper.core.snapshot import stateCells

if TYPE_CHECKING:
    from littlelib.midi.mapper.comp.mapping import Mapping
    from littlelib.midi.mapper.core.events import State
    from littlelib.midi.mapper.core.marks import Missed
    from littlelib.midi.mapper.core.profile import Control
    from littlelib.midi.mapper.core.rows import Row


class Marks:
    """Compares the map and the target values with the files of the current preset that `Presets` holds in memory
    (`set`)."""

    def __init__(self, ownerComp: COMP, mapping: Mapping):
        self._comp, self._map = ownerComp, mapping
        self.current = ""
        # The current preset's map rows (None: no map file) and value texts by target.
        self._rows: list[Row] | None = None
        self._values: dict[str, str] = {}
        self._misses: list[Missed] = []
        self._mapDiffers = False
        # The targets whose value differs from the current preset, and whether a value or the map differs (false in
        # the live state and with `Changemarks` off); set by each flush (`lit`).
        self._changed: frozenset[str] = frozenset()
        self.differs = False

    def set(self, current: str, rows: list[Row] | None, values: dict[str, str]) -> None:
        """The current preset and its files; the map is compared again."""
        self.current, self._rows, self._values = current, rows, values
        self.compare()

    def compare(self) -> None:
        """Compares the rows of the map with those of the preset's map file (after a bind); order alone is no
        change."""
        self._mapDiffers = self._rows is not None and not sameRows(self._map.rows, self._rows)

    def recalled(self, skipped: list[str]) -> None:
        """The warnings of a recall, in place of those before: the targets whose value it could not apply."""
        self._misses = missed(skipped, self._map.targets, self._map.rows)

    def lit(self, states: list[State]) -> list[State]:
        """Compares the values with the preset (while `Changemarks` is on) and sets `differs`, then lights the preset
        buttons of `states`."""
        self._changed = self._differing()
        self.differs = self._shown() and (self._mapDiffers or bool(self._changed))
        return lighted(states, self.current, self.differs)

    def stale(self) -> bool:
        """True when the targets whose value differs from the preset, on any page, changed since the last `lit`."""
        return self._differing() != self._changed

    def cells(self, profile: list[Control], states: list[State]) -> list[list[str]]:
        """The state table with the marks of the page shown: controls whose first binding differed from the preset at
        the last `lit`, and recall warnings."""
        controls = {state.control for state in states if state.target in self._changed}
        return stateCells(profile, states, controls, self._warnings())

    def _shown(self) -> bool:
        """True while a preset is current and `Changemarks` is on."""
        return bool(self.current) and bool(self._comp.par.Changemarks.eval())

    def _differing(self) -> frozenset[str]:
        """The targets of every page whose value differs from the preset; none while the marks are hidden."""
        return frozenset(changedTargets(self._reads(), self._values, self._map.params)) if self._shown() else frozenset()

    def _reads(self) -> dict[str, float]:
        """The values of the preset's targets that the map binds."""
        targets = self._map.targets
        return {target: read(par) for target in self._values if (par := targets.get(target)) is not None and par.valid}

    def _warnings(self) -> dict[str, str]:
        """The warning of each control of the page shown. A warning clears once its target can be written or the rows
        that name it change."""
        self._misses = kept(self._misses, self._map.rows, self._usable)
        if not self._misses:
            return {}
        live = layered(self._map.rows, self._map.auto.groups(), self._map.page())
        return warned(self._misses, [row for row, _ in live])

    def _usable(self, target: str) -> bool:
        par = self._map.targets.get(target)
        return par is not None and par.valid and writable(par)
