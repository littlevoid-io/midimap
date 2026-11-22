"""What passes through the session: control input, the parameter writes and actions it makes, and control states."""
from __future__ import annotations

from typing import NamedTuple

from littlelib.midi.surface.core.lights import Light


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
    # How the screen map lights the first binding; None when unbound.
    light: Light | None = None
