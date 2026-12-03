"""Turns: toggles and stepped values (int, menu) on an encoder that move by steps of the encoder, while `Encodersteps`
is on: a toggle after `Encodertogglethreshold` of them, a stepped value one step per `Encoderstepthreshold`. A relative
encoder sends its steps. Of an absolute one they are counted from its last position, and the host puts it back to the
middle when its travel runs out (`Turns.aim`)."""
from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from midimap.core.drive import Read
from midimap.core.events import Input, Write
from midimap.core.params import Binding
from midimap.core.values import isOn, nearest

if TYPE_CHECKING:
    from midimap.core.storage import Store

# The toggle of midimap, and its pars of the encoder steps that switch a toggle and that make one step of a value.
TURN = "Encodersteps"
TOGGLE = "Encodertogglethreshold"
THRESHOLD = "Encoderstepthreshold"
# Positions of a device: 7 bit.
RESOLUTION = 127
# Where the host puts an encoder back to: the device position at the middle, with travel both ways.
REST = 64 / RESOLUTION
# An encoder further than this from `REST` is put back.
REACH = 0.25


class Per(NamedTuple):
    """The steps of an encoder that switch a toggle, and that make one step of a stepped value: the defaults of the
    two pars."""

    toggle: int = 1
    value: int = 4


class Steps(NamedTuple):
    """What an encoder event moved, clockwise positive: the steps of a toggle and of a stepped value (`Per`)."""

    toggle: int
    value: int


def thresholds(store: Store) -> Per | None:
    """The thresholds of the store (a par not set: its default); None while `Encodersteps` is off."""
    default = Per()
    found = Per(store.number(TOGGLE) or default.toggle, store.number(THRESHOLD) or default.value)
    return found if store.flag(TURN) else None


def turns(kind: str, binding: Binding) -> bool:
    """True for a toggle or a stepped value on an encoder: with `Encodersteps` it moves by steps (`stepped`)."""
    return kind == "encoder" and (binding.mode == "toggle" or (binding.mode == "range" and binding.stepped))


def stepped(steps: Steps, binding: Binding, read: Read) -> Write | None:
    """The write of `steps`. A toggle is on after a step clockwise and off after one counter-clockwise. A stepped
    value moves one whole value per step towards `high` and stops at the ends of its range. None while the value
    stays."""
    value = read(binding.target)
    if binding.mode == "toggle":
        on = steps.toggle > 0
        same = steps.toggle == 0 or on == isOn(value, binding)
        return None if same else Write(binding.target, binding.high if on else binding.low)
    low, high = sorted((nearest(binding.low), nearest(binding.high)))
    way = 1 if binding.high >= binding.low else -1
    moved = float(min(max(nearest(value) + steps.value * way, low), high))
    return None if moved == value else Write(binding.target, moved)


class Turns:
    """The steps of the encoders of a device. An absolute encoder that was put back (`aim`) may still send positions
    from where it was: a position counts from the nearer of the two."""

    def __init__(self) -> None:
        # The last position each absolute encoder sent, and those put back that did not send from there yet.
        self._at: dict[str, float] = {}
        self._sent: set[str] = set()
        # The encoder steps of each control that did not make a step yet: of a toggle, of a value.
        self._left: dict[str, Steps] = {}

    def steps(self, event: Input, per: Per) -> Steps:
        """The steps an encoder event makes: one per `per` steps of the encoder; the steps left over count on. Steps
        the other way take those of a value back, and start again for a toggle: it switches back after `per.toggle`."""
        moved, left = self._moved(event), self._left.get(event.control, Steps(0, 0))
        toggle = moved + (left.toggle if left.toggle * moved > 0 else 0)
        value = moved + left.value
        made = Steps(int(toggle / per.toggle), int(value / per.value))
        self._left[event.control] = Steps(toggle - made.toggle * per.toggle, value - made.value * per.value)
        return made

    def _moved(self, event: Input) -> int:
        """The steps of an encoder event: its ticks when relative, else the device steps from the last position (the
        first position of an encoder that was not put back: none)."""
        if event.relative:
            return nearest(event.value)
        name, value = event.control, event.value
        last = self._at.get(name)
        if name in self._sent and (last is None or abs(value - REST) <= abs(value - last)):
            self._sent.discard(name)
            last = REST
        self._at[name] = value
        return 0 if last is None else nearest((value - last) * RESOLUTION)

    def aim(self, control: str, physical: float | None) -> float:
        """Where the host puts the encoder `control`, last at `physical` (None: unknown): `REST` when it is unknown or
        out of `REACH`, else where it is."""
        if physical is not None and abs(physical - REST) <= REACH:
            return physical
        self._sent.add(control)
        return REST
