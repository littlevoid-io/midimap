"""Value math of a binding: control position (0..1) to parameter value and back."""
from __future__ import annotations

import math

from littlelib.midi.mapper.core.easing import EASINGS
from littlelib.midi.mapper.core.params import Binding

# Bisection steps of `toPosition`: 2^-40 of the control's travel.
STEPS = 40
TOLERANCE = 1e-6


def clamp(value: float) -> float:
    return min(max(value, 0.0), 1.0)


def nearest(value: float) -> int:
    """Rounds half up, the same on every platform (Python's `round` rounds half to even)."""
    return math.floor(value + 0.5)


def toValue(position: float, binding: Binding) -> float:
    """The parameter value at a control position: the curve over `low`..`high`, rounded for stepped parameters."""
    value = binding.low + (binding.high - binding.low) * EASINGS[binding.curve](clamp(position))
    return float(nearest(value)) if binding.stepped else value


def toPosition(value: float, binding: Binding) -> float:
    """The control position of a parameter value, by bisection. Curves that overshoot (Back, Elastic, Bounce) have
    several positions per value: one of them is returned."""
    span = binding.high - binding.low
    if span == 0:
        return 0.0
    unit = clamp((value - binding.low) / span)
    curve = EASINGS[binding.curve]
    low, high = 0.0, 1.0
    for _ in range(STEPS):
        middle = (low + high) / 2
        low, high = (middle, high) if curve(middle) < unit else (low, middle)
    return (low + high) / 2


def matches(position: float, value: float, binding: Binding) -> bool:
    """True while `value` is what `position` produces: nothing but the control changed the parameter."""
    return abs(toValue(position, binding) - value) <= TOLERANCE * max(1.0, abs(binding.high - binding.low))


def held(position: float | None, value: float, binding: Binding) -> float:
    """The position that stands for `value`: the stored one while it still matches (it keeps the place inside a step
    of a stepped parameter), else the one computed from the value."""
    if position is not None and matches(position, value, binding):
        return position
    return toPosition(value, binding)


def nextStep(value: float, binding: Binding) -> float:
    """The whole value after `value` in the range of `binding` (either way round), back to its lowest after the
    highest."""
    low, high = sorted((nearest(binding.low), nearest(binding.high)))
    following = nearest(value) + 1
    return float(following if low <= following <= high else low)


def isOn(value: float, binding: Binding) -> bool:
    """True when `value` is nearer to `high` than to `low`."""
    return abs(value - binding.high) < abs(value - binding.low)


def valueText(value: float, binding: Binding) -> str:
    """`value` as shown on a display: the menu option, `On` / `Off` for a switch between 0 and 1, else the number
    (three significant digits, whole above 999)."""
    if binding.options:
        return binding.options[min(max(nearest(value), 0), len(binding.options) - 1)]
    if binding.mode != "range" and (binding.low, binding.high) == (0.0, 1.0):
        return "On" if value >= 0.5 else "Off"
    text = f"{value:.3g}"
    return str(nearest(value)) if binding.stepped or "e" in text else text
