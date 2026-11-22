"""Session: turns control input into parameter writes and actions, and reports the state of every control.
The parameter owns the value: the session reads it through `read` and keeps only control positions."""
from __future__ import annotations

from collections.abc import Callable, Mapping

from littlelib.midi.surface.core.events import Action, Input, State, Write
from littlelib.midi.surface.core.lights import light
from littlelib.midi.surface.core.params import ACTION, CYCLED, Binding, tint
from littlelib.midi.surface.core.profile import Control
from littlelib.midi.surface.core.values import (
    clamp,
    held,
    isOn,
    nearest,
    nextStep,
    toValue,
    valueText,
)

Read = Callable[[str], float]
# Travel per relative tick, and the 7-bit resolution of a device position.
STEP = 1 / 127
# Soft takeover: a fader within this distance of the parameter's position picks it up.
PICKUP = 0.03
# The kinds whose position the host cannot set: they write only after pickup.
TAKEOVER = ("fader",)
# The kinds whose position a new session keeps: the host sets an encoder again.
KEPT = ("fader", "button")
# The control of the profile that, while held, turns the page actions into page edits.
SHIFT = "shift"
SHIFTED = {"page.next": "page.add", "page.previous": "page.remove"}


class Session:
    def __init__(self, controls: list[Control], step: float = STEP, physical: Mapping[str, float] | None = None):
        """`physical`: the positions of the session before. Those of the controls the host cannot set are kept: a
        fader stays where it is when the map changes."""
        self._controls = controls
        self._kinds = {control.name: control.kind for control in controls}
        self._step = step
        self._bindings: dict[str, list[Binding]] = {}
        # Position per (control, target), and the last position each control had at the device.
        self._positions: dict[tuple[str, str], float] = {}
        self._physical = {name: at for name, at in (physical or {}).items() if self._kinds.get(name) in KEPT}

    @property
    def physical(self) -> dict[str, float]:
        """The last position each control had at the device."""
        return dict(self._physical)

    def bind(self, bindings: list[Binding]) -> None:
        """Sets the live bindings (one page). Bindings of unknown controls are dropped."""
        self._bindings = {}
        for binding in bindings:
            if binding.control in self._kinds:
                self._bindings.setdefault(binding.control, []).append(binding)

    def input(self, event: Input, read: Read) -> list[Write | Action]:
        """Writes and actions of one control event; empty for an unbound control or a fader waiting for pickup."""
        results = [self._apply(event, binding, read) for binding in self._bindings.get(event.control, [])]
        if not event.relative:
            self._physical[event.control] = event.value
        return [result for result in results if result is not None]

    def states(self, read: Read) -> list[State]:
        """One state per control of the profile, from its first binding."""
        return [self._state(control.name, read) for control in self._controls]

    def syncs(self, states: list[State]) -> list[tuple[str, float]]:
        """Encoders whose device position differs from their state, as (control, position); they count as sent."""
        moved = []
        for state in states:
            if state.position is None or self._kinds[state.control] != "encoder":
                continue
            if nearest(state.position / STEP) != nearest(self._physical.get(state.control, -1.0) / STEP):
                self._physical[state.control] = state.position
                moved.append((state.control, state.position))
        return moved

    def _apply(self, event: Input, binding: Binding, read: Read) -> Write | Action | None:
        if binding.mode == ACTION:
            shifted = self._physical.get(SHIFT, 0.0) > 0
            name = SHIFTED.get(binding.target, binding.target) if shifted else binding.target
            return Action(name) if event.value > 0 and not event.relative else None
        if self._kinds[event.control] == "button":
            return self._press(event, binding, read)
        return self._move(event, binding, read)

    def _press(self, event: Input, binding: Binding, read: Read) -> Write | None:
        """A toggle flips on a press; a menu or an int steps to its next value on a press; else the value follows the
        button (`high` pressed, `low` released)."""
        if binding.mode == "range" and binding.style in CYCLED:
            return Write(binding.target, nextStep(read(binding.target), binding)) if event.value > 0 else None
        if binding.mode != "toggle":
            return Write(binding.target, binding.high if event.value > 0 else binding.low)
        if event.value <= 0:
            return None
        return Write(binding.target, binding.low if isOn(read(binding.target), binding) else binding.high)

    def _move(self, event: Input, binding: Binding, read: Read) -> Write | None:
        key = (event.control, binding.target)
        base = held(self._positions.get(key), read(binding.target), binding)
        if event.relative:
            position = clamp(base + event.value * self._step)
        elif self._kinds[event.control] in TAKEOVER and not self._picked(event, base):
            return None
        else:
            position = event.value
        self._positions[key] = position
        if binding.mode != "range":
            position = 1.0 if position >= 0.5 else 0.0
        return Write(binding.target, toValue(position, binding))

    def _picked(self, event: Input, base: float) -> bool:
        """True when the fader holds the parameter: it was there, is near it, or just crossed it."""
        if abs(event.value - base) <= PICKUP:
            return True
        previous = self._physical.get(event.control)
        if previous is None:
            return False
        return previous == base or (previous - base) * (event.value - base) < 0

    def _state(self, control: str, read: Read) -> State:
        physical = self._physical.get(control)
        bound = self._bindings.get(control)
        if not bound:
            return State(control, "", "", None, None, "", physical=physical)
        binding = bound[0]
        color = tint(binding.color, binding.auto)
        if binding.mode == ACTION:
            return State(control, binding.label, "", None, color, binding.group, binding.target, False, binding.pinned,
                         light(binding, 0.0), physical=physical)
        value = read(binding.target)
        base = held(self._positions.get((control, binding.target)), value, binding)
        position = base if binding.mode == "range" else 1.0 if isOn(value, binding) else 0.0
        text = valueText(value, binding)
        return State(control, binding.label, text, position, color, binding.group, binding.target, binding.auto,
                     binding.pinned, light(binding, value), binding.curve, physical, self._waits(control, base))

    def _waits(self, control: str, base: float) -> bool:
        """True when the control writes only after pickup and its last position is further than `PICKUP` from
        `base`, the parameter's: its next move does not write."""
        physical = self._physical.get(control)
        return self._kinds[control] in TAKEOVER and physical is not None and abs(physical - base) > PICKUP
