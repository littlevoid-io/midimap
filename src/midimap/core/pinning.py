"""Pins of the map, as plans (`Undo.commit` applies one): pinned rows keep their controls on every page
(`pins.py`)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from midimap.core.edit import live
from midimap.core.pins import adopted, pin, unpinned
from midimap.core.plans import Plan, plan, refused

if TYPE_CHECKING:
    from midimap.core.groups import Groups
    from midimap.core.mapping import Mapping
    from midimap.core.rows import Row


class Pins:
    """A pin that does not fit is a plan that changes nothing, with a note. The auto group has no pins: save it to
    the map first."""

    def __init__(self, mapping: Mapping, groups: Groups):
        self._map = mapping
        self._groups = groups

    def bindings(self, controls: list[str], on: bool) -> Plan:
        """Pins the rows the map has for `controls` on the current page (`on`), or unpins them onto that page."""
        page = self._map.page()
        picked = [row for control in controls for row in live(self._map.rows, control, page)]
        return self._planned("Pin binding" if on else "Unpin binding", picked, [], on)

    def group(self, name: str, on: bool) -> Plan:
        """Pins the rows of the group `name` (`on`): laid out once in the order of the parameter dialog when they
        share controls across pages. Or unpins them onto the current page."""
        picked = [row for row in self._map.rows if row.group == name]
        order = [param.target for param in self._groups.params(name)]
        return self._planned("Pin group" if on else "Unpin group", picked, order, on)

    def _planned(self, name: str, picked: list[Row], order: list[str], on: bool) -> Plan:
        """The rows in the way move (`pins.py`); auto rows where they land are cleared, as by a drop."""
        before, page = self._map.state(), self._map.page()
        if not on:
            return plan(self._map, name, before, unpinned(self._map.rows, picked, page))
        rows = pin(self._map.rows, picked, self._map.controls, order, page)
        if isinstance(rows, str):
            return refused(self._map, rows)
        return plan(self._map, name, before, _landed(self._map, rows))


def joining(mapping: Mapping, rows: list[Row]) -> list[Row]:
    """`rows` with those new to the map that joined a pinned group pinned too (`pins.adopted`), the rows in the way
    moved; `rows` as they are where that does not fit: the group then has rows that are not pinned."""
    pinned = adopted(mapping.rows, rows, mapping.controls, mapping.page())
    return rows if pinned is None else _landed(mapping, pinned)


def _landed(mapping: Mapping, rows: list[Row]) -> list[Row]:
    """`rows`, the auto rows cleared where a row new to the map lands on a page."""
    for row in rows:
        if row.page is not None and row not in mapping.rows:
            mapping.auto.clear(row.control, row.page)
    return rows
