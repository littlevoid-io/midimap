"""Marks of the current preset without TouchDesigner (`docs/presets.md`): which values and maps differ from it, the
warnings of a recall, and the lit preset buttons."""
from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Container, Iterable, Mapping
from typing import NamedTuple

from littlelib.midi.mapper.core.actions import presetName
from littlelib.midi.mapper.core.events import State
from littlelib.midi.mapper.core.lights import Light
from littlelib.midi.mapper.core.params import Param
from littlelib.midi.mapper.core.rows import Row
from littlelib.midi.mapper.core.values import TOLERANCE, nearest

# Why a recall could not apply a value: its par is not found, or an expression or an export drives it.
MISSING, DRIVEN = "missing", "driven"
# Actions whose buttons are lit while the mapper differs from the current preset.
CHANGES = ("preset.save", "preset.reset")


class Missed(NamedTuple):
    """A value a recall could not apply: its target, why, and the map rows that named the target at the recall."""

    target: str
    reason: str
    rows: tuple[Row, ...]


def differs(value: float, stored: float, param: Param) -> bool:
    """A float differs by over `TOLERANCE` of its range (of 1 without a range); an int, a menu, a toggle when
    rounded."""
    if param.style == "float":
        return abs(value - stored) > TOLERANCE * (abs(param.high - param.low) or 1.0)
    return nearest(value) != nearest(stored)


def changedTargets(current: Mapping[str, float], stored: Mapping[str, str], params: Mapping[str, Param]) -> set[str]:
    """The targets of `current` whose value differs from their `stored` one. A target without a stored value or a
    parameter never differs."""
    return {target for target, value in current.items()
            if target in stored and target in params and differs(value, float(stored[target]), params[target])}


def sameRows(rows: Iterable[Row], other: Iterable[Row]) -> bool:
    """True when both hold the same rows; another order alone is no change."""
    return Counter(rows) == Counter(other)


def missed(skipped: Iterable[str], found: Container[str], rows: list[Row]) -> list[Missed]:
    """The warnings of a recall, one per skipped target: `driven` when its par is found, else `missing`."""
    return [Missed(target, DRIVEN if target in found else MISSING, _naming(rows, target))
            for target in dict.fromkeys(skipped)]


def kept(misses: list[Missed], rows: list[Row], usable: Callable[[str], bool]) -> list[Missed]:
    """The warnings that still hold: the target cannot be written yet and the rows that name it are those of the
    recall."""
    return [miss for miss in misses if not usable(miss.target) and _naming(rows, miss.target) == miss.rows]


def warned(misses: Iterable[Missed], live: Iterable[Row]) -> dict[str, str]:
    """The warning of each control of the `live` rows (the page shown): the reason of its first warned row."""
    reasons = {miss.target: miss.reason for miss in misses}
    controls: dict[str, str] = {}
    for row in live:
        if row.target in reasons:
            controls.setdefault(row.control, reasons[row.target])
    return controls


def lighted(states: list[State], current: str, differs: bool) -> list[State]:
    """`states` with the preset buttons lit as toggles: `preset.<name>` on while that preset is current, `preset.save`
    and `preset.reset` while the mapper `differs` from the current preset."""
    return [_lit(state, current, differs) for state in states]


def _lit(state: State, current: str, differs: bool) -> State:
    name = presetName(state.target)
    if not name and state.target not in CHANGES:
        return state
    on = name == current if name else differs
    return state._replace(position=float(on), light=Light("toggle", index=int(on)))


def _naming(rows: list[Row], target: str) -> tuple[Row, ...]:
    return tuple(row for row in rows if row.target == target)
