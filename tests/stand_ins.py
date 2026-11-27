"""Stand-ins for the TD objects the TouchDesigner side of midimap reads: par modes and pars of midimap. The host
logic runs on the ports in memory (`core/memory.py`, `core/registry.py`)."""
from __future__ import annotations

from typing import Any


class ParMode:
    CONSTANT, EXPRESSION, EXPORT, BIND = range(4)


class Value:
    """A par of midimap: a value and a mode."""

    def __init__(self, val: Any):
        self.val, self.mode = val, ParMode.CONSTANT

    def eval(self) -> Any:
        return self.val


class Dependency:
    """`tdu.Dependency`: a value; nothing depends on it outside TouchDesigner."""

    def __init__(self, val: Any = None):
        self.val = val
