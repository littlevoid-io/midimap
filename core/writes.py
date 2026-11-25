"""The write loop of the host: parameter writes and actions of the session, preset recall and reset, applied to the
targets of the current map (`Host.apply`)."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from littlelib.midi.mapper.core.actions import PRESET
from littlelib.midi.mapper.core.events import Action, Result
from littlelib.midi.mapper.core.spec import STEPS

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.mapping import Mapping
    from littlelib.midi.mapper.core.paging import Pages
    from littlelib.midi.mapper.core.plans import Plan
    from littlelib.midi.mapper.core.ports import Targets
    from littlelib.midi.mapper.core.presetplans import Presets


def applied(results: list[Result], found: dict[str, object], targets: Targets, act: Callable[[str], None]) -> list[str]:
    """Writes each value to its target of `found` (handles of `targets`) and passes each action name to `act`, in
    order. Returns the targets skipped, in order: not in `found`, no longer valid, or driven by an expression or an
    export."""
    skipped = []
    for result in results:
        if isinstance(result, Action):
            act(result.name)
            continue
        handle = found.get(result.target)
        if handle is None or not targets.valid(handle) or not targets.write(handle, result.value):
            skipped.append(result.target)
    return skipped


def acted(name: str, pages: Pages, presets: Presets, mapping: Mapping) -> Plan | None:
    """The plan of an action: a preset action (`preset.`) of `presets`, any other of `pages`. A layer step moves the
    current layer of `mapping` and has no plan: no undo step, as a pick on the panel."""
    if name in STEPS:
        mapping.step(STEPS[name])
        return None
    return presets.act(name) if name.startswith(PRESET) else pages.act(name)
