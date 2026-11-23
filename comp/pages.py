"""Pages of the map of the `surface` COMP: turning the page, adding and removing pages, as plans (`Edits.commit`
applies one and shows its page)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.surface.comp.plans import Plan, plan
from littlelib.midi.surface.core.rows import withoutPage, withPage

if TYPE_CHECKING:
    from littlelib.midi.surface.comp.mapping import Mapping


class Pages:
    """A page is the rows that name it; rows without a page are on every page. Adding and removing a page are undo
    steps; a turn changes no row and is none."""

    def __init__(self, mapping: Mapping):
        self._map = mapping

    def turn(self, step: int, extend: bool = False) -> Plan:
        """Shows the page `step` pages on, from the first page to the last one with rows. `extend` (the screen map,
        `page.next` of a control) reaches the empty page after the last one: a draft, gone once it is left without a
        binding."""
        before, page = self._map.state(), self._map.page()
        last = max(self._map.pages() + extend, page)
        return Plan("Turn page", before, before, min(max(page + step, 1), last))

    def add(self, page: int) -> Plan:
        """An empty page after `page`, shown: the rows of the pages after it, also those of the auto group, move one
        page on."""
        before = self._map.state()
        self._map.auto.addPage(page)
        return plan(self._map, "Add page", before, withPage(self._map.rows, page), page + 1)

    def remove(self, page: int) -> Plan:
        """Removes the rows of `page` (the pars of auto rows get no control again); the rows of the pages after it
        move one page back. The page before it is shown."""
        before = self._map.state()
        self._map.auto.removePage(page)
        return plan(self._map, "Remove page", before, withoutPage(self._map.rows, page), max(page - 1, 1))

    def act(self, action: str) -> Plan:
        """A page action of a control, on the page shown: `page.next`, `page.previous`; Shift turns the page buttons
        into `page.first` and `page.last` (the last page with rows). Pages are added and removed on the screen map."""
        page = self._map.page()
        if action == "page.first":
            return self.turn(1 - page)
        if action == "page.last":
            return self.turn(self._map.pages() - page)
        return self.turn(1, extend=True) if action == "page.next" else self.turn(-1)
