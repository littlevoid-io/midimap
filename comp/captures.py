"""Target values of the `mapper` COMP as a preset holds them, read from the target pars (`docs/presets.md`)."""
from __future__ import annotations

from collections.abc import Iterable
from typing import TYPE_CHECKING

from littlelib.midi.mapper.core.presets import capturable, captured

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.mapping import Mapping


def capture(mapping: Mapping, targets: Iterable[str], stored: dict[str, str]) -> dict[str, str]:
    """The value texts of `targets` (`presets.captured`) whose par is found, also outside the map, writable, and of a
    style a preset holds. A `stored` text that reads as the current value is kept."""
    ordered, ports, current = list(dict.fromkeys(targets)), mapping.targets, {}
    found = mapping.found | ports.find(target for target in ordered if target not in mapping.found)
    for target in ordered:
        handle = found.get(target)
        if handle is None or not ports.valid(handle) or not ports.writable(handle):
            continue
        param = ports.describe(target, handle)
        if param is not None and capturable(param):
            current[target] = ports.read(handle)
    return captured(ordered, current, stored)
