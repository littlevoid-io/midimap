"""Edits of the groups of the map of the `mapper` COMP and of its auto group, as plans (`Edits.commit` applies
one)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.mapper.comp.followed import offered
from littlelib.midi.mapper.comp.plans import Plan, plan
from littlelib.midi.mapper.comp.targets import (
    address,
    describe,
    dialogOrder,
    find,
    ownerPath,
    within,
)
from littlelib.midi.mapper.core.automap import Group, gathered, settled
from littlelib.midi.mapper.core.colors import loosened, tinted
from littlelib.midi.mapper.core.edit import colored, grouped
from littlelib.midi.mapper.core.pages import shown

if TYPE_CHECKING:
    from littlelib.midi.mapper.comp.mapping import Mapping
    from littlelib.midi.mapper.core.params import Param
    from littlelib.midi.mapper.core.rows import Row


class Groups:
    """A group of the map is named by the `group` cell of its rows. The auto group lives in memory: `restart`,
    `resort` and `release`."""

    def __init__(self, ownerComp: COMP, mapping: Mapping):
        self._comp = ownerComp
        self._map = mapping

    def add(self, sources: list[OP], start: str = "") -> Plan:
        """Writes the pars each of `sources` offers (`offered`) to the map from `start` on, as a group named by the
        owner path of the operator, in the order of its pars. Rows the map has for these pars move there too. Rows of
        the group without a color get the color of the group (`colors`). The content of the mapper is left out. With
        no row of these groups on the page shown, the plan shows the first page they have."""
        before, root, page = self._map.state(), self._map.root(), self._map.page()
        rows = self._map.rows
        for source in sources:
            pars = [] if within(self._comp, source) else offered(self._comp, source)
            params = [param for par in pars if (param := describe(address(root, par), par)) is not None]
            rows = settled(rows, Group(ownerPath(root, source), start, page), params, self._map.controls)
            rows = self._tinted(rows, ownerPath(root, source), page)
        names = {ownerPath(root, source) for source in sources}
        pages = {row.page or page for row in rows if row.group in names}
        return plan(self._map, "Map operator", before, rows, None if page in pages or not pages else min(pages))

    def move(self, name: str, start: str) -> Plan:
        """Moves the group `name`: its rows go to `start` and the controls after it, in the order of the parameter
        dialog of their operator (rows moved by hand are back in that order). Rows whose target is missing stay."""
        before = self._map.state()
        group = Group(name, start, self._map.page())
        return plan(self._map, "Move group", before, settled(self._map.rows, group, self.params(name), self._map.controls))

    def sort(self, name: str) -> Plan:
        """Lays the group `name` out again where it is, in the order of the parameter dialog of its operator: gaps
        close and rows that strayed are back in line."""
        before = self._map.state()
        rows = gathered(self._map.rows, name, self.params(name), self._map.controls, self._map.page())
        return plan(self._map, "Sort group", before, rows)

    def remove(self, name: str) -> Plan:
        """Removes the rows of the group `name` from the map."""
        before = self._map.state()
        return plan(self._map, "Remove group", before, [row for row in self._map.rows if row.group != name])

    def ungroup(self, name: str) -> Plan:
        """Ends the group `name`: its rows stay in the map, in no group. The first keeps the color of the group, the
        others get one of their own (`colors`)."""
        before = self._map.state()
        picked = [row for row in self._map.rows if row.group == name]
        rows = loosened(self._map.rows, picked, self._map.controls, self._map.page())
        return plan(self._map, "Ungroup", before, rows)

    def rename(self, name: str, to: str) -> Plan | None:
        """Names the group `name` `to`; with the name of another group the two are one. None without a name."""
        before = self._map.state()
        picked = [row for row in self._map.rows if row.group == name]
        return plan(self._map, "Rename group", before, grouped(self._map.rows, picked, to)) if to else None

    def color(self, name: str, color: str) -> Plan:
        """Sets the color of every row of the group `name` (`rrggbb`; empty: the default color)."""
        before = self._map.state()
        picked = [row for row in self._map.rows if row.group == name]
        return plan(self._map, "Color group", before, colored(self._map.rows, picked, color))

    def restart(self, start: str) -> Plan:
        """Moves the auto group: its rows go to `start` and the controls after it, in the order of the pars."""
        before = self._map.state()
        self._map.auto.move(start, self._map.page())
        self._map.resolve()
        return plan(self._map, "Move auto-map", before, self._map.rows)

    def resort(self) -> Plan:
        """Lays the auto group out again from its start, in the order of the pars."""
        before = self._map.state()
        self._map.auto.pack()
        self._map.resolve()
        return plan(self._map, "Sort auto-map", before, self._map.rows)

    def release(self, keep: bool = False) -> Plan:
        """Ends the auto group. `keep` first writes its rows that no row of the map hides to the map, as a group
        with a color."""
        before = self._map.state()
        rows = list(self._map.rows)
        for group in self._map.auto.groups():
            rows = self._tinted(rows + shown(rows, group), group.key, group.page) if keep else rows
        self._map.auto.remove()
        return plan(self._map, "Save auto-map" if keep else "Remove auto-map", before, rows)

    def _tinted(self, rows: list[Row], name: str, page: int) -> list[Row]:
        """`rows` with the color of the group `name` on its rows that have none."""
        return tinted(rows, [row for row in rows if row.group == name], self._map.controls, page)

    def params(self, name: str) -> list[Param]:
        """The parameters of the rows of the group `name` whose par is found, by owner, then in dialog order."""
        root = self._map.root()
        targets = {row.target for row in self._map.rows if row.group == name}
        found = [(target, par) for target in targets if (par := find(root, target)) is not None]
        found.sort(key=lambda item: dialogOrder(item[1]))
        return [param for target, par in found if (param := describe(target, par)) is not None]
