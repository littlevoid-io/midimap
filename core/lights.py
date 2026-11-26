"""The light of a binding on the panel and the device: what kind of value it shows, in how many steps, and where a
range that crosses zero starts; how lit an LED is (`level`)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from littlelib.midi.mapper.core.params import ACTION, Binding
from littlelib.midi.mapper.core.spec import HELD
from littlelib.midi.mapper.core.values import isOn, nearest, toPosition

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.events import State

# Light types that are off or on: `index` 0 or 1.
SWITCHES = ("toggle", "momentary", "pulse")


@dataclass(frozen=True)
class Light:
    # `float`, `int`, `menu`, `toggle`, `momentary`, `pulse` or `action`: `type` in the protocol.
    form: str
    # Values of an `int` or items of a `menu`; 0 for the other types.
    steps: int = 0
    # The step of the value, from 0; a switch: 1 while on (a pulse also while it flashes), else 0; None otherwise.
    index: int | None = None
    # The position of zero for a `float` whose range crosses it; None otherwise.
    origin: float | None = None


def light(binding: Binding, value: float) -> Light:
    """The light of `binding` at `value`. A button mode wins over the style of the parameter: a float bound as a
    toggle shows a toggle. In `range` mode a switch counts as an `int` of two steps."""
    if binding.mode == ACTION:
        return Light(ACTION)
    on = int(isOn(value, binding))
    if binding.mode == "toggle":
        return Light("toggle", index=on)
    if binding.mode == "pulse":
        return Light(binding.style if binding.style in HELD else "momentary", index=on)
    if binding.options:
        return _stepped("menu", len(binding.options), nearest(value))
    if binding.stepped:
        return _stepped("int", nearest(abs(binding.high - binding.low)) + 1, nearest(abs(value - binding.low)))
    crosses = min(binding.low, binding.high) < 0 < max(binding.low, binding.high)
    return Light("float", origin=toPosition(0.0, binding) if crosses else None)


def level(state: State) -> float | None:
    """How lit the LED of a control is, 0..1, by the light of its first binding: a switch off or on, a step of an int
    or a menu at `index / (steps - 1)`, a float at its position. None: full (an action)."""
    light = state.light
    if light is not None and light.index is not None:
        return light.index / max(light.steps - 1, 1) if light.form not in SWITCHES else float(light.index)
    return None if light is not None and light.form == ACTION else state.position


def _stepped(kind: str, steps: int, index: int) -> Light:
    return Light(kind, steps, min(max(index, 0), steps - 1))
