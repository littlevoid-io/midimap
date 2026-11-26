"""Session: turns control input into parameter writes and actions, and reports the state of every control.
The parameter owns the value: the session reads it through `read` and keeps only control positions. What one binding
does with an input: `drive.py`. Device input (`input`) and page input (`drive`) share it."""
from __future__ import annotations

from collections.abc import Mapping

from littlelib.midi.mapper.core.actions import heldLayer
from littlelib.midi.mapper.core.drive import (
    Read,
    acted,
    based,
    moved,
    picked,
    pressed,
    switched,
    waits,
    written,
)
from littlelib.midi.mapper.core.events import Action, Input, Result, State
from littlelib.midi.mapper.core.holds import Holds
from littlelib.midi.mapper.core.lights import light
from littlelib.midi.mapper.core.params import ACTION, Binding, tint
from littlelib.midi.mapper.core.presses import Presses
from littlelib.midi.mapper.core.profile import Control
from littlelib.midi.mapper.core.values import isOn, nearest, valueText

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
        # The layer holds (`layer.<n>`, Shift Layer): the mapper reads the layer shown from them.
        self.holds = Holds()

    @property
    def physical(self) -> dict[str, float]:
        """The last position each control had at the device."""
        return dict(self._physical)

    def down(self) -> set[str]:
        """The targets of the buttons held down (`Presses.targets`)."""
        return self._presses.targets()

    def bind(self, bindings: list[Binding]) -> None:
        """Sets the live bindings (one page). Bindings of unknown controls are dropped."""
        self._bindings = {}
        for binding in bindings:
            if binding.control in self._kinds:
                self._bindings.setdefault(binding.control, []).append(binding)

    def input(self, event: Input, read: Read) -> list[Result]:
        """Writes and actions of one control event; empty for an unbound control or a fader waiting for pickup."""
        results = self._results(event, read, takeover=True)
        if not event.relative:
            self._physical[event.control] = event.value
        return results

    def drive(self, event: Input, read: Read) -> list[Result]:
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

    def forget(self) -> None:
        """The device positions of the encoders are unknown (a start, a relight): the next `syncs` sends them all."""
        self._physical = {name: at for name, at in self._physical.items() if self._kinds.get(name) in KEPT}

    def _results(self, event: Input, read: Read, takeover: bool) -> list[Result]:
        """What every binding of the control does with `event`; `takeover`: a fader away from its value waits. A
        button release acts on the bindings its press reached (`Presses.take`)."""
        bound = self._bindings.get(event.control, [])
        if self._kinds.get(event.control) == "button":
            bound = self._presses.take(event, bound)
        results = [self._apply(event, binding, read, takeover) for binding in bound]
        return [result for result in results if result is not None]

    def _apply(self, event: Input, binding: Binding, read: Read, takeover: bool) -> Result | None:
        if binding.mode == ACTION:
            return self._acted(event, binding)
        if self._kinds[event.control] == "button":
            return pressed(event, binding, read)
        key = (event.control, binding.target)
        base = based(self._positions.get(key), read(binding.target), binding)
        switch = binding.mode != "range"
        if takeover and not switch and self._waiting(event, base):
            return None
        self._positions[key] = moved(event, base, self._step)
        return switched(base, self._positions[key], binding) if switch else written(self._positions[key], binding)

    def _acted(self, event: Input, binding: Binding) -> Action | None:
        """The action of a press. A hold (`layer.<n>`, Shift Layer) holds its layer while the control is pressed
        (`Holds`) and runs no action; a layer step is an action (`layer.next`)."""
        layer = heldLayer(binding.target)
        if layer is None:
            return acted(event, binding)
        if not event.relative:
            self.holds.press(event.control, layer, event.value > 0)
        return None

    def _waiting(self, event: Input, base: float) -> bool:
        """True when an absolute move of a takeover control does not hold the parameter at `base` yet."""
        previous = self._physical.get(event.control)
        return not event.relative and self._kinds[event.control] in TAKEOVER and not picked(event.value, base, previous)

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
        switch = binding.mode != "range"
        base = based(self._positions.get((control, binding.target)), value, binding)
        position = (1.0 if isOn(value, binding) else 0.0) if switch and self._kinds[control] == "button" else base
        text = valueText(value, binding)
        pickup = self._kinds[control] in TAKEOVER and not switch and waits(physical, base)
        return State(control, binding.label, text, position, color, binding.group, binding.target, binding.auto,
                     binding.pinned, light(binding, value), binding.curve, physical, pickup, binding.layer)
