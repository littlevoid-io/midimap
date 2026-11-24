"""Copy and paste of bindings (`docs/mapping.md#copy-and-paste`): the rows a copy takes, the controls a paste puts
them on and the map after it."""
from __future__ import annotations

from collections.abc import Collection
from typing import NamedTuple

from littlelib.midi.mapper.core.automap import Group
from littlelib.midi.mapper.core.edit import span
from littlelib.midi.mapper.core.pages import layered
from littlelib.midi.mapper.core.pins import pin
from littlelib.midi.mapper.core.profile import Control
from littlelib.midi.mapper.core.rows import Row


class Clip(NamedTuple):
    """Copied rows on the controls they were copied from, and the value texts of their targets."""

    rows: list[Row]
    values: dict[str, str]


def copied(manual: list[Row], groups: list[Group], controls: Collection[str], page: int) -> list[Row]:
    """The live rows of `controls` on `page`; an auto row as a row of no group."""
    live = layered(manual, groups, page)
    return [row._replace(group=None) if auto else row for row, auto in live if row.control in controls]


def offsets(controls: list[Control], sources: Collection[str]) -> dict[str, int]:
    """The place of each of `sources` in a paste, from 0: within a kind, its distance from the first source of that
    kind; the kinds follow one another in profile order."""
    places: dict[str, int] = {}
    base = 0
    for kind in dict.fromkeys(control.kind for control in controls if control.name in sources):
        names = [control.name for control in controls if control.kind == kind]
        indices = [index for index, name in enumerate(names) if name in sources]
        places |= {names[index]: base + index - indices[0] for index in indices}
        base += indices[-1] - indices[0] + 1
    return places


def landing(controls: list[Control], sources: Collection[str], start: str, pins: Collection[str]) -> dict[str, str]:
    """The control each of `sources` pastes onto. From `start`: the controls of its kind from there on, at the
    `offsets` of the sources, pinned controls skipped; sources beyond the last control are left out. Without `start`:
    each onto itself, unless pinned."""
    if not start:
        names = {control.name for control in controls}
        return {source: source for source in sources if source in names and source not in pins}
    slots = span(controls, start, len(controls), pins)
    return {source: slots[place] for source, place in offsets(controls, sources).items() if place < len(slots)}


def landed(clip: list[Row], controls: list[Control], start: str, pins: Collection[str]) -> list[Row]:
    """The rows of `clip` on the controls a paste puts them on (`landing`)."""
    places = landing(controls, {row.control for row in clip}, start, pins)
    return [row._replace(control=places[row.control]) for row in clip if row.control in places]


def pasted(rows: list[Row], arrived: list[Row], controls: list[Control], page: int) -> list[Row] | str:
    """`rows` with `arrived` (`landed`) on `page`, in place of the rows of `page` on their controls; rows without a
    page stay (a page row covers them). Rows of `arrived` that are pinned are pinned again, the rows in the way move
    (`pins.pin`); the reason when that does not fit."""
    loose = [row._replace(page=page, pin=False) for row in arrived]
    covered = {row.control for row in loose}
    result = [row for row in rows if row.page != page or row.control not in covered] + loose
    picked = [row for row, source in zip(loose, arrived, strict=True) if source.pin]
    return pin(result, picked, controls, [], page) if picked else result
