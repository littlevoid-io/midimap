"""The parameters the rows of a target of the map UI drive: what `open` of the protocol opens."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.surface.core.pages import layered
from littlelib.midi.surface.core.rows import isAction

if TYPE_CHECKING:
    from littlelib.midi.surface.core.automap import Group
    from littlelib.midi.surface.core.protocol import Target
    from littlelib.midi.surface.core.rows import Row


def driven(manual: list[Row], groups: list[Group], page: int, target: Target, selected: list[str]) -> list[str]:
    """The parameter targets of the rows of `target`, each once, in row order. Actions are left out."""
    rows = targetRows(manual, groups, page, target, selected)
    return list(dict.fromkeys(row.target for row in rows if not isAction(row.target)))


def targetRows(manual: list[Row], groups: list[Group], page: int, target: Target, selected: list[str]) -> list[Row]:
    """The rows of `target`: the live rows of a control, or of the controls of `selected` (target `selection`), on
    `page`; the rows of a group of the map on every page; the rows of the auto group (`groups`). A page: none."""
    kind, name = target["kind"], target["name"]
    if kind in ("control", "selection"):
        controls = set(selected if kind == "selection" else [name])
        return [row for row, _ in layered(manual, groups, page) if row.control in controls]
    if kind == "group":
        return [row for row in manual if row.group == name]
    return [row for group in groups for row in group.rows] if kind == "auto" else []
