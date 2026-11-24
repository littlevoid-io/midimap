"""The buttons a session holds down (`docs/layers.md#held-buttons`): the bindings each press reached. A press belongs
to the bindings it reached: its release acts on them, whatever the control is bound to by then (another page or
layer); the new bindings never saw a press and get no release. Layer holds: `holds.py`."""
from __future__ import annotations

from littlelib.midi.mapper.core.events import Input
from littlelib.midi.mapper.core.params import Binding


class Presses:
    def __init__(self) -> None:
        # The bindings the press of each held button reached.
        self._down: dict[str, list[Binding]] = {}

    def take(self, event: Input, bindings: list[Binding]) -> list[Binding]:
        """The bindings a button event acts on. A press acts on `bindings`, the live ones, and records them; a release
        acts on those its press recorded (none without a press)."""
        if event.relative:
            return bindings
        if event.value > 0:
            self._down[event.control] = bindings
            return bindings
        return self._down.pop(event.control, [])

    def targets(self) -> set[str]:
        """The targets of the bindings held down: a release writes to them, also once the map dropped them."""
        return {binding.target for bindings in self._down.values() for binding in bindings}
