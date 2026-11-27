"""Settings of a driver table (`driver.tsv` of a device folder, or `in_driver` of the `midimap` COMP): the name of the
device, how its ports are named, and for the generic driver the messages that start and stop it, the answer that makes
it ready, the encoder mode and the light feedback. One setting per line; `start`, `stop`, `role` and `exclude` repeat,
in order. A setting that is missing keeps its default."""
from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import TypeVar

from midimap.core.presets import textCells
from midimap.core.tables import DEFAULT, body
from midimap.drivers.support import Naming

SETTINGS_COLUMNS: tuple[str, ...] = ("setting", "value")
# Encoders send positions (`absolute`) or ticks: `offset` 64 + ticks, `twos` two's complement (127 = -1), `signed`
# bit 6 set for down (65 = -1).
ABSOLUTE = "absolute"
ENCODERS = (ABSOLUTE, "offset", "twos", "signed")
# `value`: each control with an `index` in the profile gets its position (0-127) as its source message, number `index`.
FEEDBACK = ("none", "value")
# `port`, `role`, `exclude`: the `Naming` of the ports. A role is the text of the in and of the out port name.
REPEATED = ("start", "stop", "role", "exclude")
SINGLE = ("name", "ready", "encoder", "feedback", "port")
NAME = "MIDI controller"
STATUS, SYSEX, END = 0x80, 0xF0, 0xF7
HEX = re.compile(r"[0-9A-Fa-f]{2}")
Message = tuple[int, ...]
Value = TypeVar("Value")
Given = dict[str, list[tuple[int, str]]]


@dataclass(frozen=True)
class Settings:
    name: str = NAME
    start: tuple[Message, ...] = ()
    stop: tuple[Message, ...] = ()
    # The first bytes of the message whose arrival makes the device ready; None: ready once started.
    ready: Message | None = None
    encoder: str = ABSOLUTE
    feedback: str = FEEDBACK[0]
    # How the ports are found while none is set by hand; None: they are not.
    naming: Naming | None = None


def readSettings(path: Path) -> Settings:
    """The settings of the driver table file `path`."""
    return parseSettings(textCells(path.read_text(encoding="utf-8")))


def parseSettings(cells: list[list[str]]) -> Settings:
    """Settings of a driver table. Raises on a wrong header, an unknown setting, a `SINGLE` one twice, a value outside
    its choices, a message not in hex bytes, a role not of two texts, a role or an exclude without a port."""
    given: Given = {}
    for number, (setting, value) in body(cells, SETTINGS_COLUMNS, "driver"):
        if setting not in REPEATED + SINGLE:
            raise ValueError(f"driver line {number}: setting {setting!r} is not one of {REPEATED + SINGLE}")
        if value != DEFAULT:
            given.setdefault(setting, []).append((number, value))
    twice = [setting for setting in SINGLE if len(given.get(setting, [])) > 1]
    if twice:
        raise ValueError(f"driver: settings given twice {twice}")
    return Settings(
        _single(given, "name", NAME, lambda number, value: value),
        tuple(message(number, value) for number, value in given.get("start", [])),
        tuple(message(number, value) for number, value in given.get("stop", [])),
        _single(given, "ready", None, lambda number, value: message(number, value, prefix=True)),
        _single(given, "encoder", ABSOLUTE, lambda number, value: _choice(number, "encoder", value, ENCODERS)),
        _single(given, "feedback", FEEDBACK[0], lambda number, value: _choice(number, "feedback", value, FEEDBACK)),
        _naming(given),
    )


def message(number: int, value: str, prefix: bool = False) -> Message:
    """Hex bytes `B0 7F 01` of driver line `number` as a message: a status byte, then data bytes; SysEx (`F0`) ends
    with `F7`. A `prefix` (the start of a message) may end anywhere."""
    tokens = value.split()
    if not tokens or not all(HEX.fullmatch(token) for token in tokens):
        raise _invalid(number, value)
    status, *rest = (int(token, 16) for token in tokens)
    sysex = status == SYSEX
    closed = sysex and bool(rest) and rest[-1] == END
    inner = rest[:-1] if closed else rest
    if status < STATUS or any(byte >= STATUS for byte in inner) or (sysex and not closed and not prefix):
        raise _invalid(number, value)
    return (status, *rest)


def _naming(given: Given) -> Naming | None:
    """The `Naming` of `port`, its roles and excluded texts; None without a port."""
    roles = tuple(_role(number, value) for number, value in given.get("role", []))
    excluded = tuple(value for _, value in given.get("exclude", []))
    token = _single(given, "port", None, lambda number, value: value)
    if token is None and (roles or excluded):
        raise ValueError("driver: role and exclude need a port")
    return None if token is None else Naming(token, roles, excluded)


def _role(number: int, value: str) -> tuple[str, str]:
    texts = value.split()
    if len(texts) != 2:
        raise ValueError(f"driver line {number}: role {value!r} is not the text of the in and of the out port name")
    return texts[0], texts[1]


def _invalid(number: int, value: str) -> ValueError:
    return ValueError(f"driver line {number}: message {value!r} is not a MIDI message in hex bytes (B0 7F 01)")


def _single(given: Given, setting: str, default: Value, read: Callable[[int, str], Value]) -> Value:
    values = given.get(setting)
    return default if not values else read(*values[0])


def _choice(number: int, setting: str, value: str, choices: tuple[str, ...]) -> str:
    if value not in choices:
        raise ValueError(f"driver line {number}: {setting} {value!r} is not one of {choices}")
    return value
