"""Preset names without TouchDesigner (`docs/presets.md`): names are file stems in the preset folder; the folder
listing, the stems taken, the stem of the live state, the first free name, the name of a duplicate and the step of `preset.next` and
`preset.previous`."""
from __future__ import annotations

import re
from collections.abc import Iterable

from littlelib.midi.mapper.core.actions import PRESET
from littlelib.midi.mapper.core.spec import ACTIONS

SUFFIXES = (".map.tsv", ".values.tsv")
# Characters a file stem cannot hold.
INVALID = '\\/:*?"<>|'
# Names a `preset.<name>` action cannot reach (`next`, `previous`, `new`, `save`, `reset`): those are actions of their
# own. A rename to one is refused; a file with such a stem still lists and recalls, but no target binds it by name.
RESERVED = tuple(action.removeprefix(PRESET) for action in ACTIONS if action.startswith(PRESET))
# The stem of the files of the live state; the underscore keeps it apart from user names and sorts it first.
LIVE = "_live"
NEW = "preset"
# Digits of a new number: `preset01`, `intro 02`; zero padding keeps plain name order numeric.
WIDTH = 2
# The numeric suffix of a name: its trailing ASCII digits.
SUFFIX = re.compile(r"[0-9]+\Z")


def order(name: str) -> tuple[str, str]:
    """Sort key of names: plain order of the characters, case ignored (no natural sort: `preset10` before
    `preset2`)."""
    return name.casefold(), name


def stems(files: Iterable[str], suffix: str) -> set[str]:
    """The stems of the file names that end with `suffix`."""
    return {file[:-len(suffix)] for file in files if file.endswith(suffix) and file != suffix}


def listed(files: Iterable[str]) -> list[str]:
    """The named presets among the file names of the folder: stems with both a map and a values file, sorted; the
    live state is not one."""
    names = list(files)
    both = set.intersection(*(stems(names, suffix) for suffix in SUFFIXES))
    return sorted((stem for stem in both if stem.casefold() != LIVE), key=order)


def taken(files: Iterable[str]) -> set[str]:
    """The stems with a map or a values file: names a new, copied or renamed preset cannot take."""
    names = list(files)
    return set().union(*(stems(names, suffix) for suffix in SUFFIXES))


def nameNote(name: str, names: Iterable[str]) -> str:
    """Why `name` cannot name a preset beside `names` (case ignored, as by the file system); empty when it can."""
    if not name.strip():
        return "A preset needs a name"
    if name != name.strip() or name.endswith(".") or any(char in INVALID or ord(char) < 32 for char in name):
        return f"A preset name has no {INVALID}, no control character and no space or dot at its end"
    if name.casefold() in RESERVED:
        return f"{name} is a preset action"
    if name.casefold() == LIVE:
        return f"{name} holds the live state"
    if name.casefold() in {other.casefold() for other in names}:
        return f"A preset named {name} exists"
    return ""


def numberedName(stem: str, number: int, width: int, names: Iterable[str]) -> str:
    """`<stem><number>` with the number zero-padded to `width` digits, from `number` up to the first that `names` do
    not hold, case ignored. A number that outgrows `width` takes more digits (`99`, `100`)."""
    taken = {name.casefold() for name in names}
    while f"{stem}{number:0{width}d}".casefold() in taken:
        number += 1
    return f"{stem}{number:0{width}d}"


def freeName(names: Iterable[str]) -> str:
    """The first free `preset01`, `preset02`, ...; other names such as `preset1` are only taken names."""
    return numberedName(NEW, 1, WIDTH, names)


def copyName(name: str, names: Iterable[str]) -> str:
    """The name of a duplicate of `name`: its numeric suffix (trailing ASCII digits) counted up to the first free
    number, as wide as the source's (`take09`, `take10`); without one `<name> 02`, the source counting as the first."""
    suffix = SUFFIX.search(name)
    if not suffix:
        return numberedName(f"{name} ", 2, WIDTH, names)
    digits = suffix.group()
    return numberedName(name[:suffix.start()], int(digits) + 1, len(digits), names)


def stepped(names: Iterable[str], current: str, step: int) -> str:
    """The preset `step` names after `current`, by name, round the end; from the live state (`current` empty) or a
    name not in `names` the first (step on) or the last (step back). Empty without presets."""
    ordered = sorted(names, key=order)
    if not ordered:
        return ""
    if current not in ordered:
        return ordered[0] if step > 0 else ordered[-1]
    return ordered[(ordered.index(current) + step) % len(ordered)]

