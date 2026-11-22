"""The light of a binding on the screen map: what kind of value it shows, in how many steps, and where a range that
crosses zero starts."""
from __future__ import annotations

from dataclasses import dataclass

from littlelib.midi.surface.core.params import ACTION, Binding
from littlelib.midi.surface.core.values import nearest, toPosition

# Styles of a parameter that a press drives as a pulse: `max` while held.
HELD = ("pulse", "momentary")


@dataclass(frozen=True)
class Light:
    # `float`, `int`, `menu`, `toggle`, `momentary`, `pulse` or `action`: `type` in the protocol.
    form: str
    # Values of an `int` or items of a `menu`; 0 for the other types.
    steps: int = 0
    # The step of the value, from 0; None without steps.
    index: int | None = None
    # The position of zero for a `float` whose range crosses it; None otherwise.
    origin: float | None = None


def light(binding: Binding, value: float) -> Light:
    """The light of `binding` at `value`. A button mode wins over the style of the parameter: a float bound as a
    toggle shows a toggle. In `range` mode a switch counts as an `int` of two steps."""
    if binding.mode == ACTION:
        return Light(ACTION)
    if binding.mode == "toggle":
        return Light("toggle")
    if binding.mode == "pulse":
        return Light(binding.style if binding.style in HELD else "momentary")
    if binding.options:
        return _stepped("menu", len(binding.options), nearest(value))
    if binding.stepped:
        return _stepped("int", nearest(abs(binding.high - binding.low)) + 1, nearest(abs(value - binding.low)))
    crosses = min(binding.low, binding.high) < 0 < max(binding.low, binding.high)
    return Light("float", origin=toPosition(0.0, binding) if crosses else None)


def _stepped(kind: str, steps: int, index: int) -> Light:
    return Light(kind, steps, min(max(index, 0), steps - 1))
