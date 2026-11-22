"""Pars an operator gets after it has a group in the map of the `surface` COMP join that group."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.surface.comp.followed import offered
from littlelib.midi.surface.comp.plans import Plan, plan
from littlelib.midi.surface.comp.targets import ROOT, address, describe, within
from littlelib.midi.surface.core.joins import Known, Source, grown
from littlelib.midi.surface.core.rows import PARAMETER

if TYPE_CHECKING:
    from littlelib.midi.surface.comp.mapping import Mapping


class Joins:
    """The group of an operator is a group whose rows all target that operator, named by its owner path. A par is new
    when the operator did not have it at the check before (`core/joins.py`); a par cleared from the group by hand
    stays out. Checked 4 times a second: TouchDesigner has no event for a new par."""

    def __init__(self, ownerComp: COMP, mapping: Mapping):
        self._comp = ownerComp
        self._map = mapping
        self._known: Known = {}

    def check(self) -> Plan | None:
        """The plan that adds the new pars of the operators with a group to their groups; None without any."""
        before = self._map.state()
        sources = {name: self._source(source) for name, source in self._sources().items()}
        rows, self._known = grown(self._map.rows, self._known, sources, self._map.controls, self._map.page())
        return None if rows == self._map.rows else plan(self._map, "Add parameter to group", before, rows)

    def _source(self, source: OP) -> Source:
        root = self._map.root()
        offers = [param for par in offered(self._comp, source) if (param := describe(address(root, par), par)) is not None]
        return Source(frozenset(address(root, par) for par in source.pars("*")), offers)

    def _sources(self) -> dict[str, OP]:
        """The operators with a group, by its name. The content of the surface is left out."""
        root, owners = self._map.root(), dict[str, set[str]]()
        for row in self._map.rows:
            if row.group:
                owners.setdefault(row.group, set()).add(row.target.rpartition(PARAMETER)[0])
        found = {name: root if name == ROOT else root.op(name) for name, held in owners.items() if held == {name}}
        return {name: source for name, source in found.items() if source is not None and not within(self._comp, source)}
