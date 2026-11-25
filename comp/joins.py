"""Pars an operator gets after it has a group in the map of the `mapper` COMP join that group."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.mapper.core.actions import PARAMETER
from littlelib.midi.mapper.core.joins import Known, Source, grown
from littlelib.midi.mapper.core.plans import Plan, plan

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.mapping import Mapping


class Joins:
    """The group of an operator is a group whose rows all target that operator, named by its owner path. A par is new
    when the operator did not have it at the check before (`core/joins.py`); a par cleared from the group by hand
    stays out. Checked 4 times a second: TouchDesigner has no event for a new par."""

    def __init__(self, mapping: Mapping):
        self._map = mapping
        self._known: Known = {}

    def check(self) -> Plan | None:
        """The plan that adds the new pars of the operators with a group to their groups; None without any."""
        before = self._map.state()
        sources = {name: self._source(source) for name, source in self._sources().items()}
        rows, self._known = grown(self._map.rows, self._known, sources, self._map.controls, self._map.page())
        return None if rows == self._map.rows else plan(self._map, "Add parameter to group", before, rows)

    def _source(self, source: object) -> Source:
        owners, targets = self._map.owners, self._map.targets
        offers = [param for name, par in owners.offers(source).items() if (param := targets.describe(name, par)) is not None]
        return Source(owners.present(source), offers)

    def _sources(self) -> dict[str, object]:
        """The operators with a group (`Owners` handles), by its name. The content of the mapper is left out."""
        owners = dict[str, set[str]]()
        for row in self._map.rows:
            if row.group:
                owners.setdefault(row.group, set()).add(row.target.rpartition(PARAMETER)[0])
        found = {name: self._map.owners.owner(name) for name, held in owners.items() if held == {name}}
        return {name: source for name, source in found.items() if source is not None}
