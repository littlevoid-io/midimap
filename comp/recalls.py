"""Applies the preset plans of the `surface` COMP (`docs/presets.md#recall-order`): files, values and map of a recall,
reset or delete, and its undo. The plans: `presets.py`; the current preset and the file actions: `library.py`."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from littlelib.midi.surface.comp.library import Library
from littlelib.midi.surface.core.display import LIVE as LIVE_LABEL
from littlelib.midi.surface.core.names import LIVE
from littlelib.midi.surface.core.presets import writes

if TYPE_CHECKING:
    from littlelib.midi.surface.comp.mapping import Mapping
    from littlelib.midi.surface.comp.plans import Plan
    from littlelib.midi.surface.comp.rows import State
    from littlelib.midi.surface.core.events import Action, Write

Apply = Callable[[list["Write | Action"]], list[str]]


class Recalls(Library):
    """`settle` applies a plan of `Presets` forward or back, for `Undo.commit`; `bound` follows a bind."""

    def __init__(self, ownerComp: COMP, mapping: Mapping, apply: Apply, flush: Callable[[], None]):
        super().__init__(ownerComp, mapping, flush)
        self._apply = apply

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
        """The values first, for targets only the map before binds; then the map, bound at once (`Mapping.apply`, the
        one bind of a recall); then the values again, as `Apply` writes targets of the bound map only. `preset` (None:
        it stays) becomes current, and the values skipped its recall warnings. Leaving the live state for a named preset
        writes the live state first."""
        self.note = self.note if preset is None else ""
        if preset and not self.current:
            self._write(LIVE, {})
        self._apply([*writes(values)])
        self._map.apply(state)
        if preset is not None:
            self._choose(preset)
        skipped = self._apply([*writes(values)])
        if preset is not None:
            self.marks.recalled(skipped)
            if skipped:
                self.note = f"Preset {preset or LIVE_LABEL}: skipped {' '.join(skipped)}"
            self._flush()
