"""Plans: edits of the map of the `surface` COMP that are not applied."""
from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from littlelib.midi.surface.core.pages import layered
from littlelib.midi.surface.core.preview import Live, changes

if TYPE_CHECKING:
    from littlelib.midi.surface.comp.mapping import Mapping, State
    from littlelib.midi.surface.core.protocol import Change
    from littlelib.midi.surface.core.rows import Row


class Plan(NamedTuple):
    """The name of the undo step of an edit, and the map before and after it."""

    name: str
    before: State
    after: State


def plan(mapping: Mapping, name: str, before: State, rows: list[Row]) -> Plan:
    """The plan from `before` to `rows` with the auto group as the edit left it. The auto group is put back. Rows
    that are only in another order are no change."""
    same = Counter(rows) == Counter(before[0])
    after = (before[0] if same else rows, mapping.auto.save())
    mapping.auto.restore(before[1])
    return Plan(name, before, after)


def changed(planned: Plan | None, page: int) -> list[Change]:
    """What `planned` would change on `page`, per control (None: nothing)."""
    return [] if planned is None else changes(_live(planned.before, page), _live(planned.after, page))


def _live(state: State, page: int) -> Live:
    """The live rows of `page` in `state`."""
    rows, (group, _) = state
    return layered(rows, [] if group is None else [group], page)
