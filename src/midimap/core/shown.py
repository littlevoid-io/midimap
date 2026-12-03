"""The state of one control: what its first binding shows on the device and on the pages (`Session.states`)."""
from __future__ import annotations

from typing import NamedTuple

from midimap.core.drive import Read, based, waits
from midimap.core.events import State
from midimap.core.lights import light
from midimap.core.params import ACTION, Binding, tint
from midimap.core.values import isOn, valueText

# The kinds whose position the host cannot set: they write only after pickup.
TAKEOVER = ("fader",)


class Held(NamedTuple):
    """What the session holds of a control: its kind, the position stored for its first binding, its last position
    at the device, and whether a toggle on an encoder moves by steps (`Encodersteps`)."""

    kind: str
    stored: float | None
    physical: float | None
    steps: bool


def shown(control: str, binding: Binding | None, held: Held, read: Read) -> State:
    """The state of `control` from `binding` (None: unbound). A switch on a button, and a toggle that moves by steps
    of its encoder, show an end of the travel: on 1, off 0."""
    if binding is None:
        return State(control, "", "", None, None, "", physical=held.physical)
    color = tint(binding.color, binding.auto)
    if binding.mode == ACTION:
        return State(control, binding.label, "", None, color, binding.group, binding.target, False, binding.pinned,
                     light(binding, 0.0), physical=held.physical, layer=binding.layer)
    value = read(binding.target)
    switch = binding.mode != "range"
    base = based(held.stored, value, binding)
    ends = held.kind == "button" or (held.steps and held.kind == "encoder" and binding.mode == "toggle")
    position = (1.0 if isOn(value, binding) else 0.0) if switch and ends else base
    pickup = held.kind in TAKEOVER and not switch and waits(held.physical, base)
    return State(control, binding.label, valueText(value, binding), position, color, binding.group, binding.target,
                 binding.auto, binding.pinned, light(binding, value), binding.curve, held.physical, pickup, binding.layer)
