"""Parameters as the mapping sees them on every platform, and bindings: map rows with their defaults filled in."""
from __future__ import annotations

from typing import NamedTuple

from littlelib.midi.mapper.core.actions import actionLabel
from littlelib.midi.mapper.core.rows import Row

LINEAR = "Linear.None"
STYLES = ("float", "int", "toggle", "momentary", "pulse", "menu")
# Styles a button drives by default, and their mode.
SWITCHES = {"toggle": "toggle", "momentary": "pulse", "pulse": "pulse"}
# Styles with whole-number values.
STEPPED = ("int", "menu", "toggle", "momentary", "pulse")
# Styles a button in `range` mode steps through: one value per press, from the last back to the first.
CYCLED = ("int", "menu")
ACTION = "action"
# Colors of a binding without a color of its own: a row of the map, a row of the auto group.
MANUAL_COLOR = "ffffff"
AUTO_COLOR = "0050ff"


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
    # A mode of `rows.MODES`, or `action`.
    mode: str
    low: float
    high: float
    curve: str
    label: str
    color: str | None
    stepped: bool
    options: tuple[str, ...]
    # Name of the group of the row; empty without one.
    group: str
    # True for a row of the auto group (in memory), False for a row of the map.
    auto: bool
    # True for a pinned row.
    pinned: bool = False
    # The style of the parameter (`STYLES`); `action` for an action.
    style: str = "float"
    # The layer of the row; empty: the base layer.
    layer: str = ""


def tint(color: str | None, auto: bool) -> str:
    """The color a binding shows in."""
    return color or (AUTO_COLOR if auto else MANUAL_COLOR)


def resolve(row: Row, param: Param, auto: bool = False) -> Binding:
    """The binding of a parameter row: cells left at their default follow `param`."""
    mode = row.mode or SWITCHES.get(param.style, "range")
    low = param.low if row.low is None else row.low
    high = param.high if row.high is None else row.high
    stepped = param.style in STEPPED
    return Binding(row.control, row.target, mode, low, high, row.curve or LINEAR, row.label or param.label, row.color,
                   stepped, param.options, row.group or "", auto, row.pin, param.style, row.layer)


def action(row: Row) -> Binding:
    """The binding of an action row: a press runs the action named by the target."""
    label = row.label or actionLabel(row.target)
    return Binding(row.control, row.target, ACTION, 0.0, 1.0, LINEAR, label, row.color, True, (), row.group or "", False,
                   row.pin, ACTION, row.layer)

