"""Session: turns control input into parameter writes and actions, and reports the state of every control.
The parameter owns the value: the session reads it through `read` and keeps only control positions. What one binding
does with an input: `drive.py`. Device input (`input`) and page input (`drive`) share it."""
from __future__ import annotations

from collections.abc import Mapping

from midimap.core.actions import heldLayer
from midimap.core.drive import (
    Read,
    acted,
    based,
    moved,
    picked,
    pressed,
    switched,
    written,
)
from midimap.core.events import Action, Input, Result, State
from midimap.core.holds import Holds
from midimap.core.params import ACTION, Binding
from midimap.core.presses import Presses
from midimap.core.profile import Control
from midimap.core.shown import TAKEOVER, Held, shown
from midimap.core.turns import Per, Steps, Turns, stepped, turns
from midimap.core.values import nearest

# Travel per relative tick, and the 7-bit resolution of a device position.
STEP = 1 / 127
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
        # The encoder steps per step of a toggle and of a stepped value (`turns.py`); None: they move by position.
        self._turn: Per | None = None
        self._turned = Turns()
        # Position per (control, target), and the last position each control had at the device.
        self._positions: dict[tuple[str, str], float] = {}
        self._physical = {name: at for name, at in (physical or {}).items() if self._kinds.get(name) in KEPT}
        self._presses = Presses()
        # The layer holds (`layer.<n>`, Shift Layer): the layer shown is read from them.
        self.holds = Holds()

    @property
    def physical(self) -> dict[str, float]:
        """The last position each control had at the device."""
        return dict(self._physical)

    def down(self) -> set[str]:
        """The targets of the buttons held down (`Presses.targets`)."""
        return self._presses.targets()

    def bind(self, bindings: list[Binding], turn: Per | None = None) -> None:
        """Sets the live bindings (one page). Bindings of unknown controls are dropped. `turn`: toggles and stepped
        values on encoders move by steps of the encoder (`turns.stepped`); None: by position."""
        self._bindings, self._turn = {}, turn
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
        """Encoders whose device position differs from their state, as (control, position); they count as sent. An
        encoder that moves by steps stays where it is, or goes back to the middle (`Turns.aim`)."""
        encoders = [(name, self._turned.aim(name, self._physical.get(name)) if self._turns(name) else state.position)
                    for state in states if state.position is not None and self._kinds[name := state.control] == "encoder"]
        moves = [(name, at) for name, at in encoders if nearest(at / STEP) != nearest(self._physical.get(name, -1.0) / STEP)]
        self._physical.update(moves)
        return moves

    def forget(self) -> None:
        """The device positions of the encoders are unknown (a start, a relight): the next `syncs` sends them all."""
        self._physical = {name: at for name, at in self._physical.items() if self._kinds.get(name) in KEPT}

    def _results(self, event: Input, read: Read, takeover: bool) -> list[Result]:
        """What every binding of the control does with `event`; `takeover` (device input): a fader away from its
        value waits, and an encoder counts its steps (`Turns.steps`; None from the page: it sends a position). A
        button release acts on the bindings its press reached (`Presses.take`)."""
        bound = self._bindings.get(event.control, [])
        kind = self._kinds.get(event.control)
        if kind == "button":
            bound = self._presses.take(event, bound)
        steps = self._turned.steps(event, self._turn or Per()) if takeover and kind == "encoder" else None
        results = [self._apply(event, binding, read, takeover, steps) for binding in bound]
        return [result for result in results if result is not None]

    def _apply(self, event: Input, binding: Binding, read: Read, takeover: bool, steps: Steps | None) -> Result | None:
        if binding.mode == ACTION:
            return self._acted(event, binding)
        if self._kinds[event.control] == "button":
            return pressed(event, binding, read)
        if steps is not None and self._turn and turns("encoder", binding):
            return stepped(steps, binding, read)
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

    def _turns(self, control: str) -> bool:
        """True when the first binding of `control` moves by steps of its encoder."""
        bound = self._bindings.get(control, [])
        return bool(self._turn and bound) and turns(self._kinds[control], bound[0])

    def _state(self, control: str, read: Read) -> State:
        binding = next(iter(self._bindings.get(control, [])), None)
        kind = self._kinds[control]
        stored = None if binding is None else self._positions.get((control, binding.target))
        held = Held(kind, stored, self._physical.get(control), self._turn is not None)
        return shown(control, binding, held, read)
