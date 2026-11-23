"""The drivers of the menu `Driver`, the default first, and what they support (`support.py`)."""
from __future__ import annotations

import littlelib.midi.mapper.drivers.lcxl3 as lcxl3
from littlelib.midi.mapper.drivers.generic import Generic
from littlelib.midi.mapper.drivers.settings import Settings
from littlelib.midi.mapper.drivers.support import Support

DRIVERS = {"lcxl3": lcxl3, "generic": Generic(Settings())}
SUPPORTS: dict[str, Support] = {name: driver.SUPPORT for name, driver in DRIVERS.items()}
# The default driver sets the default ports and profile.
DEFAULT = SUPPORTS[next(iter(DRIVERS))]
# The drivers whose encoders switch between positions and ticks.
RELATIVE = tuple(name for name, support in SUPPORTS.items() if support.relative)


def floored() -> dict[str, float]:
    """The kinds with an LED floor on any driver, each with the default of the first driver that has it."""
    floors: dict[str, float] = {}
    for support in SUPPORTS.values():
        for kind, floor in support.floors.items():
            floors.setdefault(kind, floor)
    return floors


FLOORS = floored()


def lit(kind: str) -> tuple[str, ...]:
    """The drivers with an LED floor of `kind`."""
    return tuple(name for name, support in SUPPORTS.items() if kind in support.floors)
