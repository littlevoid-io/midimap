"""What passes through the session: control input, the parameter writes and actions it makes, and control states."""
from __future__ import annotations

from typing import NamedTuple

from littlelib.midi.mapper.core.lights import Light


class Input(NamedTuple):
    control: str
    # Position 0..1 (a button: 1 pressed, 0 released), or ticks when `relative`.
    value: float
    relative: bool = False


class Write(NamedTuple):
    target: str
    value: float


class Action(NamedTuple):
    name: str


class Shown(NamedTuple):
    """A layer control event: `layer` is the layer shown from now on (`docs/layers.md`)."""
    layer: int


# What one control event makes.
Result = Write | Action | Shown


class State(NamedTuple):
    control: str
    label: str
    text: str
    # None: unbound or an action.
    position: float | None
    color: str | None
    # Name of the group of the first binding; empty without one.
    group: str
    # Target of the first binding; empty when unbound.
    target: str = ""
    # True when the first binding is a row of the auto group.
    auto: bool = False
    # True when the first binding is pinned.
    pinned: bool = False
    # How the panel lights the first binding; None when unbound.
    light: Light | None = None
    # Mapping curve of the first binding (a name of `utils/easing`); empty when unbound or an action.
    curve: str = ""
    # Where the control is at the device (0..1; a button: 1 pressed), bound or not; None until it sent or was sent one.
    physical: float | None = None
    # True when the control writes only after pickup and is not where the parameter is: it waits for pickup.
    pickup: bool = False
    # The layer of the first binding; 1: the base layer (also unbound).
    layer: int = 1
