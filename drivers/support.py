"""What a driver supports (`SUPPORT` of each driver): the pars of the `mapper` COMP enable from it, and the default
driver sets the default ports and profile."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Support:
    # The item of the driver in the menu `Driver`.
    label: str
    # Encoders switch between positions and ticks (`Relativeencoders`).
    relative: bool = False
    # The default LED brightness at position 0 of each kind with an LED (`Ledmin<kind>`).
    floors: Mapping[str, float] = field(default_factory=dict)
    # The default in and out port names; the profile file in `profiles/`.
    ports: tuple[str, str] = ("", "")
    profile: str = ""
