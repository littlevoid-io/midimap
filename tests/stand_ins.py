"""Stand-ins for the TD objects the TouchDesigner side of the mapper reads: par modes and pars of the mapper. The host
logic runs on the ports in memory (`core/memory.py`, `core/registry.py`)."""
from __future__ import annotations

from typing import Any


class ParMode:
    CONSTANT, EXPRESSION, EXPORT, BIND = range(4)


class Value:
    """A par of the mapper: a value and a mode."""

    def __init__(self, val: Any):
        self.val, self.mode = val, ParMode.CONSTANT

    def eval(self) -> Any:
        return self.val
