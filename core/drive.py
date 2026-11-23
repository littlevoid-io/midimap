"""What one binding does with one control input: the action it runs, the value a press or a move writes, and soft
takeover. `Session` holds the positions these rules read; device input and page input share them."""
from __future__ import annotations

from collections.abc import Callable

from littlelib.midi.surface.core.events import Action, Input, Write
from littlelib.midi.surface.core.params import CYCLED, Binding
from littlelib.midi.surface.core.values import clamp, isOn, nextStep, toValue

Read = Callable[[str], float]
# Soft takeover: a fader within this distance of the parameter's position picks it up.
PICKUP = 0.03
# The control of the profile that, while held, turns the page actions into jumps to the last and the first page.
SHIFT = "shift"
SHIFTED = {"page.next": "page.last", "page.previous": "page.first"}


def acted(event: Input, binding: Binding, shifted: bool) -> Action | None:
    """The action of a press; with `shifted` (`SHIFT` held) a page action jumps to the last or first page."""
    if event.value <= 0 or event.relative:
        return None
    return Action(SHIFTED.get(binding.target, binding.target) if shifted else binding.target)


def pressed(event: Input, binding: Binding, read: Read) -> Write | None:
    """A toggle flips on a press; a menu or an int steps to its next value on a press; else the value follows the
    button (`high` pressed, `low` released)."""
    if binding.mode == "range" and binding.style in CYCLED:
        return Write(binding.target, nextStep(read(binding.target), binding)) if event.value > 0 else None
    if binding.mode != "toggle":
        return Write(binding.target, binding.high if event.value > 0 else binding.low)
    if event.value <= 0:
        return None
    return Write(binding.target, binding.low if isOn(read(binding.target), binding) else binding.high)


def moved(event: Input, base: float, step: float) -> float:
    """The position after a move: ticks of `step` from `base` when relative, else the event's position."""
    return clamp(base + event.value * step) if event.relative else event.value


def written(position: float, binding: Binding) -> Write:
    """The write of a position; a binding other than a range switches at the middle."""
    if binding.mode != "range":
        position = 1.0 if position >= 0.5 else 0.0
    return Write(binding.target, toValue(position, binding))


def picked(value: float, base: float, previous: float | None) -> bool:
    """True when a fader at `value` holds the parameter at `base`: it was there (`previous`, its last position), is
    near it, or just crossed it."""
    if abs(value - base) <= PICKUP:
        return True
    if previous is None:
        return False
    return previous == base or (previous - base) * (value - base) < 0


def waits(physical: float | None, base: float) -> bool:
    """True when a fader's last position is further than `PICKUP` from `base`: its next move does not write."""
    return physical is not None and abs(physical - base) > PICKUP
