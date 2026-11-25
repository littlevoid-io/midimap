"""The clipboard of the `mapper` COMP: bindings and values copied on the panel and pasted as a plan
(`docs/mapping.md#copy-and-paste`). It lives in memory, beside the map: a recall leaves it, so a copy reaches another
preset."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.mapper.comp.captures import capture
from littlelib.midi.mapper.core.clipboard import Clip, copied, landed, pasted
from littlelib.midi.mapper.core.plans import Plan, plan, refused
from littlelib.midi.mapper.core.rows import pinned

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.mapping import Mapping

# The note of a paste before any copy.
EMPTY = "Nothing copied yet"


class Clipboard:
    """`copy` keeps the live rows of controls of the page shown and the values of their targets; `paste` returns the
    plan that binds them on the page shown and writes the values, one undo step as a recall."""

    def __init__(self, mapping: Mapping):
        self._map = mapping
        self._clip: Clip | None = None

    def copy(self, controls: list[str]) -> None:
        """Copies the live rows of `controls` on the page shown (an auto row without its group) and the values of
        their targets (`capture`: as a preset holds them). Controls without a binding keep the clip before."""
        rows = copied(self._map.rows, self._map.auto.groups(), set(controls), self._map.page())
        if rows:
            self._clip = Clip(rows, capture(self._map, [row.target for row in rows], {}))

    def paste(self, start: str) -> Plan:
        """The plan of a paste on the page shown: from `start` on, the copied controls keep their places within a
        kind (`core/clipboard.py`); without `start`, onto the controls they were copied from. The rows there are
        replaced, pinned controls skipped, auto rows there cleared. The values of the rows that land are written.
        Refused, with a note, before any copy or when copied pins do not fit."""
        if self._clip is None:
            return refused(self._map, EMPTY)
        before, page, shown = self._map.state(), self._map.page(), self._map.rows
        arrived = landed(self._clip.rows, self._map.controls, start, pinned(shown))
        rows = pasted(shown, arrived, self._map.controls, page)
        if isinstance(rows, str):
            return refused(self._map, rows)
        for row in rows:
            if row.page is not None and row not in shown:
                self._map.auto.clear(row.control, row.page)
        values = {row.target: self._clip.values[row.target] for row in arrived if row.target in self._clip.values}
        old = capture(self._map, values, {})
        return plan(self._map, "Paste bindings", before, rows)._replace(values=(old, values))
