"""Pages of the map: turning the page, moving and removing pages, as plans (`Undo.commit` applies one and shows its
page). A new page is the draft after the last one, reached by a turn. Which rows are live on a page: `pages.py`."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.mapper.core.pages import shownAfterRemoval
from littlelib.midi.mapper.core.plans import Plan, whole
from littlelib.midi.mapper.core.rows import renumbered, withoutPage, withPageMoved

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.mapping import Mapping


class Pages:
    """A page is the rows that name it; rows without a page are on every page. Moving and removing a page are undo
    steps; a turn changes no row and is none."""

    def __init__(self, mapping: Mapping):
        self._map = mapping

    def turn(self, step: int, extend: bool = False) -> Plan:
        """Shows the page `step` pages on, from the first page to the last one with rows. `extend` (the panel,
        `page.next` of a control) reaches the empty page after the last one: a draft, gone once it is left without a
        binding."""
        before, page = self._map.state(), self._map.page()
        last = max(self._map.pages() + extend, page)
        return Plan("Turn page", before, before, min(max(page + step, 1), last))

    def move(self, page: int, to: int) -> Plan | None:
        """Page `page` takes the place `to`; the pages between move one toward the place it left (`renumbered`), with
        the rows of the auto group, on every layer. Rows without a page stay. The page shown stays shown, under its new number. None
        unless both are pages with rows: the draft does not move."""
        pages = self._map.pages()
        if not (1 <= page <= pages and 1 <= to <= pages):
            return None
        before, shown = self._map.state(), renumbered(self._map.page(), page, to)
        self._map.followed.movePage(page, to)
        return whole(self._map, "Move page", before, withPageMoved(self._map.all, page, to), shown)

    def remove(self, page: int) -> Plan:
        """Removes the rows of `page` on every layer (the pars of auto rows get no control again); the rows of the pages
        after it move one page back. The page shown stays (`shownAfterRemoval`): the page before `page` when it was
        `page`."""
        before, shown = self._map.state(), shownAfterRemoval(self._map.page(), page)
        self._map.followed.removePage(page)
        return whole(self._map, "Remove page", before, withoutPage(self._map.all, page), shown)

    def act(self, action: str) -> Plan | None:
        """A page action of a control, on the page shown: `page.next`, `page.previous`, `page.first`, `page.last` (the
        last page with rows); None for another action. Pages are moved and removed on the panel."""
        page = self._map.page()
        if action == "page.next":
            return self.turn(1, extend=True)
        steps = {"page.previous": -1, "page.first": 1 - page, "page.last": self._map.pages() - page}
        return self.turn(steps[action]) if action in steps else None
