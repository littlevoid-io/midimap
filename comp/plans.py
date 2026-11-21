"""Plans: edits of the map of the `surface` COMP that are not applied."""
from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from littlelib.midi.surface.core.pages import layered
from littlelib.midi.surface.core.preview import Live, changes

if TYPE_CHECKING:
    from littlelib.midi.surface.comp.mapping import State
    from littlelib.midi.surface.core.protocol import Change


class Plan(NamedTuple):
    """The name of the undo step of an edit, and the map before and after it."""

    name: str
    before: State
    after: State


def changed(plan: Plan | None, page: int) -> list[Change]:
    """What `plan` would change on `page`, per control (None: nothing)."""
    return [] if plan is None else changes(_live(plan.before, page), _live(plan.after, page))


def _live(state: State, page: int) -> Live:
    """The live rows of `page` in `state`."""
    rows, (group, _) = state
    return layered(rows, [] if group is None else [group], page)
