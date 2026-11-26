"""What the device shows (`docs/device.md`): states, encoder positions and the title, sent through the `Device` port
as messages of its driver, each only when it changed."""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.device import Device
    from littlelib.midi.mapper.core.display import Lines
    from littlelib.midi.mapper.core.events import State
    from littlelib.midi.mapper.core.profile import Control


def placed(states: list[State], moves: list[tuple[str, float]]) -> list[State]:
    """`states` with the encoder positions `moves` sent (`Session.syncs`) as their `physical`: the device is there."""
    at = dict(moves)
    return [state._replace(physical=at[state.control]) if state.control in at else state for state in states]


class Feedback:
    """`show` sends what changed; the host calls it only while the device is `ready` (`Live._show`). `forget` makes the
    next one send everything again."""

    def __init__(self, device: Device):
        self._device = device
        # What the device shows: the states and title lines sent; None: unknown.
        self._sent: dict[str, State] = {}
        self._title: Lines | None = None

    def forget(self) -> None:
        """The next `show` sends every state and the title again."""
        self._sent, self._title = {}, None

    def show(self, controls: list[Control], states: list[State], positions: list[tuple[str, float]], title: Lines) -> None:
        """Sends what changed since the last call: the states, the `title` lines of the resting display (a driver
        without a display sends none), and the encoder `positions` (control, position)."""
        device = self._device
        driver = device.current()
        messages = driver.feedback(controls, self._sent, states, device.floors())
        byName = {control.name: control for control in controls}
        for control, position in positions:
            messages += driver.position(byName[control], position)
        if title != self._title:
            messages += driver.title(*title)
        device.send(messages)
        self._sent, self._title = {state.control: state for state in states}, title
