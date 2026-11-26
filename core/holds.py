"""The layer holds of a session (`docs/layers.md#shown-layer`): the controls held down that hold a layer, and the
layer they show over the current layer (`Layer`). The last hold event wins; a pick on the panel pauses the holds until
the next one."""
from __future__ import annotations

from littlelib.midi.mapper.core.actions import SHIFTED


class Holds:
    def __init__(self) -> None:
        # The layer each held control holds (`SHIFTED`: Shift Layer), in the order they were pressed.
        self._held: dict[str, int] = {}
        # True after a pick on the panel while a hold is held: the layer picked is shown.
        self._paused = False

    def hold(self, control: str, layer: int) -> None:
        self._held.pop(control, None)
        self._held[control] = layer
        self._paused = False

    def press(self, control: str, layer: int, down: bool) -> None:
        """A press of `control` (`down`) holds `layer`; its release ends the hold."""
        if down:
            self.hold(control, layer)
        else:
            self.release(control)

    def release(self, control: str) -> None:
        """Ends the hold of `control`; the hold pressed last that is still held shows its layer again."""
        self._held.pop(control, None)
        self._paused = False

    def pick(self) -> None:
        """A pick on the panel: the current layer is shown until the next hold event."""
        self._paused = bool(self._held)

    @property
    def active(self) -> int | None:
        """The layer of the hold pressed last that is still held; None without one, or while paused."""
        return None if self._paused else next(reversed(self._held.values()), None)

    @property
    def shifted(self) -> bool:
        """True while Shift Layer is the active hold: its Shift bindings are live."""
        return self.active == SHIFTED

    def shown(self, current: int, top: int) -> int:
        """The layer shown over `current`: that of the active hold, the one above `current` for Shift Layer (up to
        `top`, the new layer after the last one), else `current`."""
        active = self.active
        if active is None:
            return current
        return min(current + 1, max(current, top)) if active == SHIFTED else active
