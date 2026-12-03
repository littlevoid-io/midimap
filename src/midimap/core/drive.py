"""What one binding does with one control input: the action it runs, the value a press or a move writes, and soft
takeover. `Session` holds the positions these rules read; device input and page input share them."""
from __future__ import annotations

from collections.abc import Callable

from midimap.core.events import Action, Input, Write
from midimap.core.params import Binding
from midimap.core.spec import CYCLED, HELD
from midimap.core.values import clamp, held, isOn, nextStep, toValue

Read = Callable[[str], float]
# Soft takeover: a fader within this distance of the parameter's position picks it up.
PICKUP = 0.03
# A switch on an encoder or a fader is on from this position up.
MIDDLE = 0.5
# The toggle of midimap: a toggle on an encoder switches by the direction of a move (`turned`).
TURN = "Toggleonturn"
# Where the host keeps the encoder of such a toggle: the 7-bit position at the middle, with travel both ways.
REST = 64 / 127


def acted(event: Input, binding: Binding) -> Action | None:
    """The action of a press."""
    return None if event.value <= 0 or event.relative else Action(binding.target)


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


def based(stored: float | None, value: float, binding: Binding) -> float:
    """The position of a binding on an encoder or a fader: `stored` while it stands for `value` (`held`). A switch
    of a held style (pulse, momentary) keeps the position of its control: its value tells nothing about it."""
    if stored is not None and binding.mode != "range" and binding.style in HELD:
        return stored
    return held(stored, value, binding)


def moved(event: Input, base: float, step: float) -> float:
    """The position after a move: ticks of `step` from `base` when relative, else the event's position."""
    return clamp(base + event.value * step) if event.relative else event.value


def written(position: float, binding: Binding) -> Write:
    """The write of a position of a `range` binding."""
    return Write(binding.target, toValue(position, binding))


def switched(base: float, position: float, binding: Binding) -> Write | None:
    """A switch binding (`toggle`, `pulse`) on an encoder or a fader: on from the middle up. It writes only when the
    control crosses the middle from `base` to `position`: `high` on the way up (a pulse fires once), `low` on the way
    down (a momentary lets go)."""
    on = position >= MIDDLE
    if on == (base >= MIDDLE):
        return None
    return Write(binding.target, binding.high if on else binding.low)


def turns(kind: str, binding: Binding) -> bool:
    """True for a toggle on an encoder: while `Toggleonturn` is on it switches by direction (`turned`)."""
    return kind == "encoder" and binding.mode == "toggle"


def turned(event: Input, binding: Binding, read: Read) -> Write | None:
    """A toggle that switches by direction: on with a move clockwise, off with one counter-clockwise, at the first
    step. Relative: the sign of the ticks, without an end. A position: its side of `REST`, where the host puts the
    encoder back (`Session.syncs`); one the host cannot set is on above it. No write while the toggle is there."""
    turn = event.value if event.relative else event.value - REST
    if turn == 0 or (turn > 0) == isOn(read(binding.target), binding):
        return None
    return Write(binding.target, binding.high if turn > 0 else binding.low)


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
