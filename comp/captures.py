"""Target values of the `surface` COMP as a preset holds them, read from the target pars (`docs/presets.md`)."""
from __future__ import annotations

from collections.abc import Iterable
from typing import TYPE_CHECKING

from littlelib.midi.surface.comp.targets import describe, find, read, writable
from littlelib.midi.surface.core.presets import capturable, captured

if TYPE_CHECKING:
    from littlelib.midi.surface.comp.mapping import Mapping


def capture(mapping: Mapping, targets: Iterable[str], stored: dict[str, str]) -> dict[str, str]:
    """The value texts of `targets` (`presets.captured`) whose par is found, also outside the map, writable, and of a
    style a preset holds. A `stored` text that reads as the current value is kept."""
    root, ordered, current = mapping.root(), list(dict.fromkeys(targets)), {}
    for target in ordered:
        par = mapping.targets.get(target)
        par = find(root, target) if par is None else par
        if par is None or not par.valid or not writable(par):
            continue
        param = describe(target, par)
        if param is not None and capturable(param):
            current[target] = read(par)
    return captured(ordered, current, stored)
