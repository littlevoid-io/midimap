"""The buttons a session holds down (`docs/layers.md`): the layer each holds (`layer.<n>`) and the bindings its press
reached. A layer change releases a held button whose bindings differ on the new layer."""
from __future__ import annotations

from littlelib.midi.mapper.core.drive import Read, pressed
from littlelib.midi.mapper.core.events import Input, Write
from littlelib.midi.mapper.core.params import ACTION, Binding


class Presses:
    def __init__(self) -> None:
        # The layer each held control holds, in the order they were pressed.
        self._holds: dict[str, int] = {}
        # The bindings the press of each held button reached.
        self._down: dict[str, list[Binding]] = {}
        # Held buttons released by a layer change: their own release writes nothing.
        self._released: set[str] = set()

    @property
    def held(self) -> int:
        """The layer of the control pressed last that holds one; 0: none."""
        return next(reversed(self._holds.values()), 0)

    def hold(self, control: str, layer: int) -> None:
        self._holds[control] = layer

    def take(self, event: Input, bindings: list[Binding]) -> bool:
        """Records a press (with the `bindings` it reaches) or a release of a button. A release ends the hold and the
        press of the control, whatever it is bound to now. False for a release a layer change took already."""
        if event.relative:
            return True
        if event.value > 0:
            self._down[event.control] = bindings
            return True
        self._holds.pop(event.control, None)
        self._down.pop(event.control, None)
        taken = event.control in self._released
        self._released.discard(event.control)
        return not taken

    def released(self, bindings: dict[str, list[Binding]], read: Read) -> list[Write]:
        """Releases the held buttons whose bindings differ in `bindings` (of another layer): the writes of a release
        of the bindings their press reached (a momentary binding writes its off value). A button whose binding falls
        through stays held."""
        moved = {control: before for control, before in self._down.items() if bindings.get(control, []) != before}
        for control in moved:
            del self._down[control]
        self._released.update(moved)
        writes = [pressed(Input(control, 0.0), binding, read) for control, before in moved.items()
                  for binding in before if binding.mode != ACTION]
        return [write for write in writes if write is not None]
