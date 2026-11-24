"""Session: turns control input into parameter writes and actions, and reports the state of every control.
The parameter owns the value: the session reads it through `read` and keeps only control positions. What one binding
does with an input: `drive.py`. Device input (`input`) and page input (`drive`) share it."""
from __future__ import annotations

from collections.abc import Mapping

from littlelib.midi.mapper.core.actions import layerNumber
from littlelib.midi.mapper.core.drive import (
    Read,
    acted,
    moved,
    picked,
    pressed,
    waits,
    written,
)
from littlelib.midi.mapper.core.events import Action, Input, State, Write
from littlelib.midi.mapper.core.lights import light
from littlelib.midi.mapper.core.params import ACTION, Binding, tint
from littlelib.midi.mapper.core.presses import Presses
from littlelib.midi.mapper.core.profile import Control
from littlelib.midi.mapper.core.values import held, isOn, nearest, valueText

# Travel per relative tick, and the 7-bit resolution of a device position.
STEP = 1 / 127
# The kinds whose position the host cannot set: they write only after pickup.
TAKEOVER = ("fader",)
# The kinds whose position a new session keeps: the host sets an encoder again.
KEPT = ("fader", "button")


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
        self._presses = Presses()

    @property
    def physical(self) -> dict[str, float]:
        """The last position each control had at the device."""
        return dict(self._physical)

    @property
    def held(self) -> int:
        """The layer held at the device (`Presses.held`); 0: none."""
        return self._presses.held

    def bind(self, bindings: list[Binding]) -> None:
        """Sets the live bindings (one page). Bindings of unknown controls are dropped."""
        self._bindings = {}
        for binding in bindings:
            if binding.control in self._kinds:
                self._bindings.setdefault(binding.control, []).append(binding)

    def relayer(self, bindings: list[Binding], read: Read) -> list[Write]:
        """Sets the live bindings of another layer (`bind`). A held button whose bindings differ there is released:
        a binding that writes on release (momentary) writes its off value now, and the later release writes nothing.
        Toggles and the other controls keep their state."""
        self.bind(bindings)
        return self._presses.released(self._bindings, read)

    def input(self, event: Input, read: Read) -> list[Write | Action]:
        """Writes and actions of one control event; empty for an unbound control or a fader waiting for pickup."""
        results = self._results(event, read, takeover=True)
        if not event.relative:
            self._physical[event.control] = event.value
        return results

    def drive(self, event: Input, read: Read) -> list[Write | Action]:
        """Writes and actions of a control input from the page (a position): like `input`, without soft takeover and
        without moving the device position. A fader away from the new value then waits for pickup."""
        return self._results(event, read, takeover=False)

    def states(self, read: Read) -> list[State]:
        """One state per control of the profile, from its first binding."""
        return [self._state(control.name, read) for control in self._controls]

    def syncs(self, states: list[State]) -> list[tuple[str, float]]:
        """Encoders whose device position differs from their state, as (control, position); they count as sent."""
        encoders = [(state.control, state.position) for state in states
                    if state.position is not None and self._kinds[state.control] == "encoder"]
        moves = [(name, at) for name, at in encoders if nearest(at / STEP) != nearest(self._physical.get(name, -1.0) / STEP)]
        self._physical.update(moves)
        return moves

    def _results(self, event: Input, read: Read, takeover: bool) -> list[Write | Action]:
        """What every binding of the control does with `event`; `takeover`: a fader away from its value waits. Button
        presses and releases go to `Presses` first: a release a layer change took writes nothing."""
        bound = self._bindings.get(event.control, [])
        if self._kinds.get(event.control) == "button" and not self._presses.take(event, bound):
            return []
        results = [self._apply(event, binding, read, takeover) for binding in bound]
        return [result for result in results if result is not None]

    def _apply(self, event: Input, binding: Binding, read: Read, takeover: bool) -> Write | Action | None:
        if binding.mode == ACTION:
            return self._acted(event, binding)
        if self._kinds[event.control] == "button":
            return pressed(event, binding, read)
        key = (event.control, binding.target)
        base = held(self._positions.get(key), read(binding.target), binding)
        if takeover and self._waiting(event, base):
            return None
        self._positions[key] = moved(event, base, self._step)
        return written(self._positions[key], binding)

    def _acted(self, event: Input, binding: Binding) -> Action | None:
        """The action of a press; a layer action (`layer.<n>`) holds its layer while the control is pressed, and runs
        no action."""
        layer = layerNumber(binding.target)
        if not layer:
            return acted(event, binding)
        if event.value > 0 and not event.relative:
            self._presses.hold(event.control, layer)
        return None

    def _waiting(self, event: Input, base: float) -> bool:
        """True when an absolute move of a takeover control does not hold the parameter at `base` yet."""
        previous = self._physical.get(event.control)
        return not event.relative and self._takes(event.control) and not picked(event.value, base, previous)

    def _takes(self, control: str) -> bool:
        """True when the control writes only after pickup."""
        return self._kinds[control] in TAKEOVER

    def _state(self, control: str, read: Read) -> State:
        physical = self._physical.get(control)
        bound = self._bindings.get(control)
        if not bound:
            return State(control, "", "", None, None, "", physical=physical)
        binding = bound[0]
        color = tint(binding.color, binding.auto)
        if binding.mode == ACTION:
            return State(control, binding.label, "", None, color, binding.group, binding.target, False, binding.pinned,
                         light(binding, 0.0), physical=physical, layer=binding.layer)
        value = read(binding.target)
        base = held(self._positions.get((control, binding.target)), value, binding)
        position = base if binding.mode == "range" else 1.0 if isOn(value, binding) else 0.0
        text = valueText(value, binding)
        pickup = self._takes(control) and waits(physical, base)
        return State(control, binding.label, text, position, color, binding.group, binding.target, binding.auto,
                     binding.pinned, light(binding, value), binding.curve, physical, pickup, binding.layer)
