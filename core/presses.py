"""The buttons a session holds down (`docs/layers.md`): the bindings each press reached, the layer each holds
(`layer.<n>`) and the layer a hold event shows. A press belongs to the bindings it reached: its release acts on them,
whatever the control is bound to by then (another page or layer); the new bindings never saw a press and get no
release."""
from __future__ import annotations

from littlelib.midi.mapper.core.events import Input
from littlelib.midi.mapper.core.params import Binding


class Presses:
    def __init__(self) -> None:
        # The layer each held control holds, in the order they were pressed.
        self._holds: dict[str, int] = {}
        # The bindings the press of each held button reached.
        self._down: dict[str, list[Binding]] = {}

    def hold(self, control: str, layer: int) -> int:
        """Holds `layer` while `control` is pressed; returns the layer shown: `layer`."""
        self._holds[control] = layer
        return layer

    def release(self, control: str) -> int:
        """Ends the hold of `control`; returns the layer shown: that of the hold pressed last still held, else 1."""
        self._holds.pop(control, None)
        return next(reversed(self._holds.values()), 1)

    def take(self, event: Input, bindings: list[Binding]) -> list[Binding]:
        """The bindings a button event acts on. A press acts on `bindings`, the live ones, and records them; a release
        acts on those its press recorded (none without a press)."""
        if event.relative:
            return bindings
        if event.value > 0:
            self._down[event.control] = bindings
            return bindings
        return self._down.pop(event.control, [])
