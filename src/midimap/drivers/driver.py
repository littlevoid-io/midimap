"""The driver of a device: everything its driver table (`settings.py`) sets up, and the hooks a device's `driver.py`
overrides in one subclass where the table cannot express the device (`docs/agents/new-device-driver.md`). Without a
table: no start, absolute encoders, no feedback, no display."""
from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, ClassVar

import midimap.drivers.identity as identity
from midimap.core.events import Input, State
from midimap.core.lights import level
from midimap.core.profile import ABSOLUTE, PITCH_BEND, Control, sourceName, sourceStatus
from midimap.core.values import nearest
from midimap.drivers.midi import FULL, READY, Color, Message, Report, rgb, scaled, ticks
from midimap.drivers.support import Support

if TYPE_CHECKING:
    from midimap.drivers.settings import Settings


class Driver:
    """The host calls `start`, `stop`, `decode`, `feedback`, `ready`, `position`, `title`; hooks say "Hook"."""

    # The device answers the start through `report`: it is ready once `ready` says so. A table `ready` sets it too.
    HANDSHAKE: bool = False
    # The device answers the identity request (`identity.py`): a host sees another host on it.
    IDENTIFY: ClassVar[bool] = False
    # Encoders switch between positions and ticks (`Relativeencoders`; `connect` gets `relative`).
    RELATIVE: ClassVar[bool] = False
    # The kinds with an RGB LED (`light`) and the default brightness of each at level 0 (`Ledmin<kind>`).
    FLOORS: ClassVar[Mapping[str, float]] = {}

    def __init__(self, settings: Settings, label: str = ""):
        """`label`: the item in the menu `Driver`; empty: the name of the settings."""
        self.settings = settings
        self.NAME = settings.name
        self.HANDSHAKE = self.HANDSHAKE or settings.ready is not None
        self.SUPPORT = Support(label or settings.name, self.RELATIVE, self.FLOORS, settings.naming)

    def start(self, controls: list[Control], relative: bool = False) -> list[Message]:
        """The table's `start`, then `connect`."""
        return [*self.settings.start, *self.connect(controls, relative)]

    def stop(self) -> list[Message]:
        """`disconnect`, then the table's `stop`."""
        return [*self.disconnect(), *self.settings.stop]

    def decode(self, sources: dict[str, Control], message: Message) -> Input | Report | None:
        """An identity report (`IDENTIFY`), a device answer (`report`), else control input (`input`)."""
        found = identity.decode(message) if self.IDENTIFY else None
        return found or self.report(message) or self.input(sources, message)

    def feedback(self, controls: list[Control], previous: dict[str, State], states: list[State],
                 floors: Mapping[str, float]) -> list[Message]:
        """The messages that bring the device from the `previous` states (by control; empty: unknown) to `states`,
        for the controls with an `index`, each field only when it changed. `floors`: the brightness of an LED at
        level 0 per kind (`Ledmin<kind>`)."""
        indexed = {control.name: control for control in controls if control.index is not None}
        return [message for state in states if state.control in indexed
                for message in self._changes(indexed[state.control], previous.get(state.control), state, floors)]

    def _changes(self, control: Control, before: State | None, state: State,
                 floors: Mapping[str, float]) -> list[Message]:
        """The table's value echo, `light`, `label` and `value`, in that order, of the fields that changed."""
        index = control.index or 0
        messages: list[Message] = []
        echo = self.settings.feedback == "value" and sourceStatus(control.source) & 0xF0 != PITCH_BEND
        if echo and (before is None or echoed(before) != echoed(state)):
            messages.append((sourceStatus(control.source), index, echoed(state)))
        floor = floors[control.kind] if control.kind in self.FLOORS else None
        if floor is not None and (before is None or shade(before, floor) != shade(state, floor)):
            messages += self.light(control, index, shade(state, floor))
        if before is None or before.label != state.label:
            messages += self.label(control, index, state.label)
        if before is None or before.text != state.text:
            messages += self.value(control, index, state.text)
        return messages

    def connect(self, controls: list[Control], relative: bool) -> list[Message]:
        """Hook: messages that start the device after the table's `start`; `relative`: encoders send ticks."""
        return []

    def disconnect(self) -> list[Message]:
        """Hook: messages that release the device before the table's `stop`."""
        return []

    def report(self, message: Message) -> Report | None:
        """Hook: the report of a device answer; None for other messages. The table's `ready`: `Report(READY, 1)`."""
        ready = self.settings.ready
        return Report(READY, 1) if ready is not None and message[:len(ready)] == ready else None

    def ready(self, report: Report) -> bool:
        """Hook: whether the device is ready after `report` (no identity report): its value is not 0."""
        return bool(report.value)

    def input(self, sources: dict[str, Control], message: Message) -> Input | None:
        """Hook: the control input of a message. The table: a 3-byte message of a profile source; a button 0 or 1, an
        encoder ticks by its encoding (its own, else the table's `encoder`), else the value 0..1 (`scaled`)."""
        control = sources.get(sourceName(message[0], message[1]) or "") if len(message) == 3 else None
        if control is None:
            return None
        encoding = (control.encoding or self.settings.encoder) if control.kind == "encoder" else ABSOLUTE
        if encoding != ABSOLUTE:
            return Input(control.name, float(ticks(message[2], encoding)), relative=True)
        position = scaled(message)
        return Input(control.name, float(position > 0) if control.kind == "button" else position)

    def light(self, control: Control, index: int, color: Color) -> list[Message]:
        """Hook: an LED of a kind in `FLOORS` at `index` changed to `color` (black: off or unbound)."""
        return []

    def label(self, control: Control, index: int, text: str) -> list[Message]:
        """Hook: the label of the control at `index` changed (empty: unbound)."""
        return []

    def value(self, control: Control, index: int, text: str) -> list[Message]:
        """Hook: the value text of the control at `index` changed."""
        return []

    def position(self, control: Control, value: float) -> list[Message]:
        """Hook: sets an absolute encoder to `value` (0..1). The table's value echo sends positions with the states."""
        return []

    def title(self, preset: str, page: str, note: str) -> list[Message]:
        """Hook: the resting display text (`core/display.py`): the preset, the page, the layer and page note."""
        return []


def bySource(controls: list[Control]) -> dict[str, Control]:
    return {control.source: control for control in controls}


def echoed(state: State) -> int:
    """The value echo (0-127) of a control state: its position; full for an action, 0 when unbound."""
    if state.color is None:
        return 0
    return FULL if state.position is None else nearest(state.position * FULL)


def shade(state: State, floor: float) -> Color:
    """The LED colour of a state: its colour at the brightness of its level (`core/lights.py`), from `floor` at level
    0 to full at 1, full without a level (an action); black when unbound."""
    lit = level(state)
    return rgb(state.color, 1.0 if lit is None else floor + (1 - floor) * lit)
