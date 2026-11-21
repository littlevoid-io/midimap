"""Parameters as the mapping sees them on every platform, and bindings: map rows with their defaults filled in."""
from __future__ import annotations

from typing import NamedTuple

from littlelib.midi.surface.surface_rows import ACTIONS, Row

LINEAR = "Linear.None"
STYLES = ("float", "int", "toggle", "pulse", "menu")
# Styles a button drives by default, and their mode.
SWITCHES = {"toggle": "toggle", "pulse": "pulse"}
# Styles with whole-number values.
STEPPED = ("int", "menu", "toggle", "pulse")
ACTION = "action"


class Param(NamedTuple):
    """A parameter of the host (a TD custom par, a DialKit or lil-gui control). A menu ranges over its option indices;
    `low`..`high` of a toggle or pulse is 0..1."""

    target: str
    label: str
    style: str
    low: float = 0.0
    high: float = 1.0
    options: tuple[str, ...] = ()
    # Page or folder the parameter sits on.
    group: str = ""


class Binding(NamedTuple):
    control: str
    target: str
    # A mode of `surface_rows.MODES`, or `action`.
    mode: str
    low: float
    high: float
    curve: str
    label: str
    color: str | None
    stepped: bool
    options: tuple[str, ...]
    # Key of the auto group the binding comes from; empty for a row of the map.
    group: str


def resolve(row: Row, param: Param, group: str = "") -> Binding:
    """The binding of a parameter row: cells left at their default follow `param`."""
    mode = row.mode or SWITCHES.get(param.style, "range")
    low = param.low if row.low is None else row.low
    high = param.high if row.high is None else row.high
    stepped = param.style in STEPPED
    return Binding(row.control, row.target, mode, low, high, row.curve or LINEAR, row.label or param.label, row.color,
                   stepped, param.options, group)


def action(row: Row) -> Binding:
    """The binding of an action row: a press runs the action named by the target."""
    label = row.label or ACTIONS[row.target]
    return Binding(row.control, row.target, ACTION, 0.0, 1.0, LINEAR, label, row.color, True, (), "")

