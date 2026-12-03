"""Slots: the controls that parameters are laid on, by their type or in sequence (`Dropinsequence`)."""
from __future__ import annotations

from midimap.core.params import Param
from midimap.core.profile import Control
from midimap.core.spec import SWITCHES

# Control kinds a parameter takes, in order of preference: everything but switches, and switches (toggle, pulse).
CONTINUOUS = ("encoder", "fader")
SWITCH = ("button",)
# The toggle of midimap: the groups of the map are laid out in sequence, not by type.
SEQUENCE = "Dropinsequence"


def kindSlots(controls: list[Control], kinds: tuple[str, ...]) -> list[str]:
    """Controls of `kinds` with feedback: by kind, then in profile order."""
    return [control.name for kind in kinds for control in controls if control.kind == kind and control.index is not None]


def batches(params: list[Param], controls: list[Control], sequence: bool = False) -> list[tuple[list[Param], list[str]]]:
    """`params` with the controls they are laid on, in turn. By type: everything but switches on the encoders, then
    the faders; switches on the buttons. `sequence`: all of them on every control with feedback, in profile order."""
    if sequence:
        return [(params, [control.name for control in controls if control.index is not None])]
    return [([param for param in params if (param.style in SWITCHES) == switch], kindSlots(controls, kinds))
            for kinds, switch in ((CONTINUOUS, False), (SWITCH, True))]
