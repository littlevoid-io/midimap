"""Value math of a binding: control position (0..1) to parameter value and back."""
from __future__ import annotations

import math

from midimap.core.easing import EASINGS
from midimap.core.params import Binding

TOLERANCE = 1e-6
# Bisection steps of `toPosition`: down to neighbouring floats from 2^-12 up, 2^-64 of the travel below.
STEPS = 64


def clamp(value: float) -> float:
    return min(max(value, 0.0), 1.0)


def nearest(value: float) -> int:
    """Rounds half up, the same on every platform (Python's `round` rounds half to even)."""
    return math.floor(value + 0.5)


def toValue(position: float, binding: Binding) -> float:
    """The parameter value at a control position: the curve over `low`..`high`, rounded for stepped parameters."""
    value = _unrounded(clamp(position), binding)
    return float(nearest(value)) if binding.stepped else value


def toPosition(value: float, binding: Binding) -> float:
    """The control position of a parameter value: of two neighbouring floats, the one whose unrounded value is nearer
    (the upper on a tie). A value that a position from 2^-12 up produces maps back to a position that produces it
    again (`Linear.None` over 0..1: the value itself). Curves that overshoot (Back, Elastic, Bounce) have several positions per value: one of them is returned."""
    curve, low, span = EASINGS[binding.curve], binding.low, binding.high - binding.low
    if span == 0:
        return 0.0
    value = min(max(value, min(low, binding.high)), max(low, binding.high))
    lower, upper = 0.0, 1.0
    for _ in range(STEPS):
        middle = (lower + upper) / 2
        if middle in (lower, upper):
            break
        reached = low + span * curve(middle)
        lower, upper = (middle, upper) if (reached < value if span > 0 else reached > value) else (lower, middle)
    return lower if abs(_unrounded(lower, binding) - value) < abs(_unrounded(upper, binding) - value) else upper


def _unrounded(position: float, binding: Binding) -> float:
    return binding.low + (binding.high - binding.low) * EASINGS[binding.curve](position)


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
