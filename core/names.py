"""Preset names without TouchDesigner (`docs/presets.md`): names are file stems in the preset folder; the folder
listing, the first free name and the step of `preset.next` and `preset.previous`."""
from __future__ import annotations

from collections.abc import Iterable

from littlelib.midi.surface.core.rows import ACTIONS, PRESET

SUFFIXES = (".map.tsv", ".values.tsv")
# Characters a file stem cannot hold.
INVALID = '\\/:*?"<>|'
# Names a `preset.<name>` action cannot reach: `preset.next`, `preset.previous` are actions of their own.
RESERVED = tuple(action.removeprefix(PRESET) for action in ACTIONS if action.startswith(PRESET))
NEW = "preset"


def order(name: str) -> tuple[str, str]:
    """Sort key of names: by name, ignoring case."""
    return name.casefold(), name


def listed(files: Iterable[str]) -> list[str]:
    """The presets among the file names of the folder: stems with a map or a values file, sorted."""
    stems = {file[:-len(suffix)] for file in files for suffix in SUFFIXES if file.endswith(suffix) and file != suffix}
    return sorted(stems, key=order)


def nameNote(name: str, names: Iterable[str]) -> str:
    """Why `name` cannot name a preset beside `names` (case ignored, as by the file system); empty when it can."""
    if not name.strip():
        return "A preset needs a name"
    if name != name.strip() or name.endswith(".") or any(char in INVALID or ord(char) < 32 for char in name):
        return f"A preset name has no {INVALID}, no control character and no space or dot at its end"
    if name.casefold() in RESERVED:
        return f"{name} is a preset action"
    if name.casefold() in {other.casefold() for other in names}:
        return f"A preset named {name} exists"
    return ""


def freeName(names: Iterable[str]) -> str:
    """The first `preset<n>` from 1 that `names` do not hold, case ignored."""
    taken = {name.casefold() for name in names}
    number = 1
    while f"{NEW}{number}" in taken:
        number += 1
    return f"{NEW}{number}"


def stepped(names: Iterable[str], current: str, step: int) -> str:
    """The preset `step` names after `current`, by name, round the end; without a current one the first (step on) or
    the last (step back). Empty without presets."""
    ordered = sorted(names, key=order)
    if not ordered:
        return ""
    if current not in ordered:
        return ordered[0] if step > 0 else ordered[-1]
    return ordered[(ordered.index(current) + step) % len(ordered)]
