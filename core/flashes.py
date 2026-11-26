"""The lights of pulses and actions (`docs/device.md#pulse-lights`). A pulse keeps no value: a light that only followed
it would show for no time (a press shorter than a flush, TouchDesigner's pulse within one cook). A control bound to a
pulse or an action is lit (`Light.index` 1) while its button is held (`Session.down`; a hold of a layer too) or its
pulse reads on (a press in the panel of a library), and at least `FLASH` seconds from when it came on or was fired
(`fire`: a write of the host, as an encoder crossing its middle, or an action run); a flush then turns it off. A button
also takes position 1, which the generic driver sends and by which the panel lights an action."""
from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import replace
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.device import Device
    from littlelib.midi.mapper.core.events import State

FLASH = 0.2
# A timer of the host may end a little early (TouchDesigner: whole frames): a flash this close to its end is over.
EARLY = 0.05
# The light forms that flash: a pulse, an action (`core/params.py` `ACTION`).
FLASHING = ("pulse", "action")


def isPulse(state: State) -> bool:
    return state.light is not None and state.light.form in FLASHING


def flashed(state: State, buttons: set[str]) -> State:
    """`state` lit; a button also at position 1."""
    light = None if state.light is None else replace(state.light, index=1)
    return state._replace(light=light, position=1.0 if state.control in buttons else state.position)


class Flashes:
    def __init__(self, device: Device, flush: Callable[[], None]):
        self._device, self._flush = device, flush
        # When the flash of each pulse ends; the pulses bound, and those on, at the last `lit`.
        self._until: dict[str, float] = {}
        self._pulses: set[str] = set()
        self._on: set[str] = set()

    def fire(self, targets: Iterable[str]) -> None:
        """`targets` were fired: those that are bound pulses flash from now."""
        for target in set(targets) & self._pulses:
            self._start(target)

    def lit(self, states: list[State], buttons: set[str], down: set[str]) -> list[State]:
        """`states` with the pulses lit while held (`down`), read on, or flashing; those on `buttons` at position 1."""
        pulses = [state for state in states if isPulse(state)]
        on = {state.target for state in pulses if state.target in down or (state.light and state.light.index)}
        for target in on - self._on:
            self._start(target)
        self._pulses, self._on = {state.target for state in pulses}, on
        now = self._device.now()
        self._until = {target: until for target, until in self._until.items() if until - now > EARLY}
        lit = on | self._until.keys()
        return [flashed(state, buttons) if isPulse(state) and state.target in lit else state for state in states]

    def _start(self, target: str) -> None:
        self._until[target] = self._device.now() + FLASH
        self._device.later(FLASH, self._flush)
