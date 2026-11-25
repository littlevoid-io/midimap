"""Plans: edits of the map that are not applied (`undo.py` applies one)."""
from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from littlelib.midi.mapper.core.pages import composed
from littlelib.midi.mapper.core.preview import Live, changes

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.mapping import Mapping
    from littlelib.midi.mapper.core.protocol import Change
    from littlelib.midi.mapper.core.rows import Row
    from littlelib.midi.mapper.core.state import State
    from littlelib.midi.mapper.core.storage import Texts


class Plan(NamedTuple):
    """The name of the undo step of an edit, the map before and after it, the page shown after it (None: the page
    stays) and a note for the user (why a refused edit changes nothing). A recall or a reset also carries target
    values (before, after; value texts by target) and a recall the current preset (before, after; empty: the live
    state). A delete carries the preset it removes: its name and the texts of its files, written back by an undo."""

    name: str
    before: State
    after: State
    page: int | None = None
    note: str = ""
    values: tuple[dict[str, str], dict[str, str]] | None = None
    preset: tuple[str, str] | None = None
    removed: tuple[str, Texts] | None = None

    def changes(self) -> bool:
        """True when the plan changes the map, the auto group, values or the current preset, or deletes a preset."""
        pairs = ((self.before, self.after), self.values, self.preset)
        return self.removed is not None or any(pair is not None and pair[0] != pair[1] for pair in pairs)


def plan(mapping: Mapping, name: str, before: State, rows: list[Row], page: int | None = None) -> Plan:
    """The plan from `before` to `rows`, the rows of the layer shown (`Rows.rows`), with the auto group as the edit
    left it (`whole`)."""
    return whole(mapping, name, before, mapping.merged(rows), page)


def whole(mapping: Mapping, name: str, before: State, rows: list[Row], page: int | None = None) -> Plan:
    """The plan from `before` to `rows` of every layer with the auto group as the edit left it. The auto group is put
    back. Rows that are only in another order are no change."""
    same = Counter(rows) == Counter(before[0])
    after = (before[0] if same else rows, mapping.followed.save())
    mapping.followed.restore(before[1])
    return Plan(name, before, after, page)


def refused(mapping: Mapping, note: str) -> Plan:
    """The plan of an edit that changes nothing, and why."""
    before = mapping.state()
    return Plan("", before, before, note=note)


def changed(planned: Plan | None, page: int, layer: int = 1) -> list[Change]:
    """What `planned` would change on `page` of `layer`, per control (None: nothing)."""
    if planned is None:
        return []
    return changes(_live(planned.before, page, layer), _live(planned.after, page, layer))


def _live(state: State, page: int, layer: int) -> Live:
    """The live rows of `page` on `layer` in `state`."""
    rows, (group, _) = state
    return composed(rows, [] if group is None else [group], page, layer)
