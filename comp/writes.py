"""The write loop of the `mapper` COMP: parameter writes and actions of the session, preset recall and reset, applied
to the target pars of the current map (`MapperExt.Apply`)."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from littlelib.midi.mapper.comp.targets import write
from littlelib.midi.mapper.core.actions import PRESET
from littlelib.midi.mapper.core.events import Action, Result, Shown

if TYPE_CHECKING:
    from littlelib.midi.mapper.comp.pages import Pages
    from littlelib.midi.mapper.comp.plans import Plan
    from littlelib.midi.mapper.comp.presets import Presets


def applied(results: list[Result], targets: dict[str, Par], act: Callable[[str], None],
            show: Callable[[int], None]) -> list[str]:
    """Writes each value to its par of `targets`, passes each action name to `act` and each layer shown to `show`, in
    order. Returns the targets skipped, in order: not in `targets`, no longer valid, or driven by an expression or an
    export."""
    skipped = []
    for result in results:
        if isinstance(result, Action):
            act(result.name)
            continue
        if isinstance(result, Shown):
            show(result.layer)
            continue
        par = targets.get(result.target)
        if par is None or not par.valid or not write(par, result.value):
            skipped.append(result.target)
    return skipped


def acted(name: str, pages: Pages, presets: Presets) -> Plan | None:
    """The plan of an action: a preset action (`preset.`) of `presets`, any other of `pages`."""
    return presets.act(name) if name.startswith(PRESET) else pages.act(name)
