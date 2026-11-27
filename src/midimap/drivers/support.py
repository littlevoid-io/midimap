"""What a driver supports (`SUPPORT` of each driver, `driver.py`): the pars of the `midimap` COMP enable from it, and
`Naming` finds the ports of the device (`core/detection.py`), from the port settings of its driver table
(`settings.py`)."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Naming:
    """How the ports of the device are named. `token`: the device among the port names, a whole word, followed by
    its unit number (`LCXL3 1`) or by none (`Minilab3`, unit 0). `roles`: the text of the in and of the out port name of each role, in order of preference; a port
    with none comes last. `excluded`: text of port names never tried."""

    token: str
    roles: tuple[tuple[str, str], ...] = ()
    excluded: tuple[str, ...] = ()


@dataclass(frozen=True)
class Support:
    # The item of the driver in the menu `Driver`.
    label: str
    # Encoders switch between positions and ticks (`Relativeencoders`).
    relative: bool = False
    # The default LED brightness at position 0 of each kind with an LED (`Ledmin<kind>`).
    floors: Mapping[str, float] = field(default_factory=dict)
    # How its ports are found while `Inport` and `Outport` are empty; None: they are not.
    naming: Naming | None = None
