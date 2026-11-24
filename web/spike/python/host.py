"""Spike host without TouchDesigner: the Launch Control XL 3 driver and a `Session` on a generated map. `receive` takes
one device message (as `Binder.Receive`); `flush` returns the feedback bytes of what changed (as `Binder.Flush`, once per
animation frame). Targets are values in memory; actions are counted, not run."""
from __future__ import annotations

import gc
import time
from pathlib import Path

import littlelib.midi.mapper.drivers.lcxl3 as lcxl3
from littlelib.midi.mapper.core.defaults import defaults
from littlelib.midi.mapper.core.display import Lines, titleLines
from littlelib.midi.mapper.core.events import Action, Input, State
from littlelib.midi.mapper.core.pages import bindings
from littlelib.midi.mapper.core.params import Param
from littlelib.midi.mapper.core.presets import textCells
from littlelib.midi.mapper.core.profile import Control, bindable, parseProfile
from littlelib.midi.mapper.core.rows import Row
from littlelib.midi.mapper.core.session import Session
from littlelib.midi.mapper.drivers.generic import bySource

PROFILE = Path(__file__).parent / "littlelib/midi/mapper/profiles/lcxl3.tsv"
# One color per row of the device, as groups of a map would have.
COLORS = ("ff0000", "00ff00", "8000ff", "ffaa00")


def target(control: Control) -> str:
    return f"spike/{control.name}:Value"


def params(controls: list[Control]) -> dict[str, Param]:
    """One parameter per control: a toggle per button, else a float over 0..1."""
    return {target(control): Param(target(control), control.name, "toggle" if control.kind == "button" else "float")
            for control in controls}


def rows(controls: list[Control]) -> list[Row]:
    """The default bindings of the profile (page and layer actions), every other control bound to its parameter."""
    own = defaults(controls)
    taken = {row.control for row in own}
    free = [control for control in controls if control.name not in taken]
    return own + [Row(control.name, target(control), color=COLORS[control.row % len(COLORS)]) for control in free]


def flat(messages: list[tuple[int, ...]]) -> list[int]:
    return [byte for message in messages for byte in message]


class Host:
    def __init__(self):
        self.controls = bindable(parseProfile(textCells(PROFILE.read_text())))
        self._byName = {control.name: control for control in self.controls}
        self._sources = bySource(self.controls)
        self._rows = rows(self.controls)
        self.values = dict.fromkeys(params(self.controls), 0.0)
        self.session = Session(self.controls)
        self.session.bind(bindings(self._rows, [], 1, params(self.controls), self.controls))
        self._sent: dict[str, State] = {}
        self._title: Lines | None = None
        # Targets written since the last `changes`, the actions run, Python GC pauses in ms.
        self._changed: dict[str, float] = {}
        self.actions = 0
        self._pauses: list[float] = []
        self._collecting = 0.0
        gc.callbacks.append(self._collected)

    def start(self) -> list[int]:
        """The bytes that put the device in DAW mode with absolute encoders."""
        return flat(lcxl3.start(self.controls))

    def receive(self, *message: int) -> None:
        event = lcxl3.decode(self._sources, message)
        if not isinstance(event, Input):
            return
        for result in self.session.input(event, self.read):
            if isinstance(result, Action):
                self.actions += 1
            else:
                self.values[result.target] = self._changed[result.target] = result.value

    def flush(self) -> list[int]:
        """The feedback bytes of the states, encoder positions and title that changed since the last flush."""
        states = self.session.states(self.read)
        messages = lcxl3.feedback(self.controls, self._sent, states)
        for name, position in self.session.syncs(states):
            messages += lcxl3.position(self._byName[name], position)
        title = titleLines("", self._rows, [], 1)
        if title != self._title:
            messages += lcxl3.title(*title)
        self._sent, self._title = {state.control: state for state in states}, title
        return flat(messages)

    def forget(self) -> None:
        """The next flush sends every state and the title again (`Device.forget`)."""
        self._sent, self._title = {}, None

    def changes(self) -> dict[str, float]:
        """The targets written since the last call, with their values."""
        changed, self._changed = self._changed, {}
        return changed

    def pauses(self) -> list[float]:
        """The Python GC pauses in ms since the last call."""
        pauses, self._pauses = self._pauses, []
        return pauses

    def read(self, name: str) -> float:
        return self.values[name]

    def _collected(self, phase: str, _info: dict[str, int]) -> None:
        if phase == "start":
            self._collecting = time.perf_counter()
        else:
            self._pauses.append((time.perf_counter() - self._collecting) * 1000)
