"""Joins: the pars an operator gets after it has a group in the map join that group, as plans (`Undo.commit` applies
one)."""
from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from littlelib.midi.mapper.core.actions import PARAMETER
from littlelib.midi.mapper.core.automap import joined
from littlelib.midi.mapper.core.params import Param
from littlelib.midi.mapper.core.pins import pin, pinnedGroups
from littlelib.midi.mapper.core.plans import Plan, plan
from littlelib.midi.mapper.core.profile import Control
from littlelib.midi.mapper.core.rows import Row

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.mapping import Mapping

# Targets of every par each operator with a group had at a check, by the name of its group.
Known = dict[str, frozenset[str]]


class Source(NamedTuple):
    """An operator with a group, at a check."""

    # Targets of every par it has, also of those a control cannot drive (disabled, not constant, built-in).
    present: frozenset[str]
    # The parameters a control can drive, in parameter order.
    offers: list[Param]


def grown(manual: list[Row], known: Known, sources: dict[str, Source], controls: list[Control],
          page: int) -> tuple[list[Row], Known]:
    """`manual` with the offered pars each of `sources` did not have at the check before (`known`) in its group
    (`joined`), and what is known now. A par it had is not new, also one it did not offer then: a par that gets
    enabled, or a built-in par when `Builtinpars` goes on, joins no group. A source new to `known` adds none. A par
    that joins a pinned group is pinned; it stays out when no control of its kind is free on every page."""
    rows = manual
    for name, source in sources.items():
        before = known.get(name, source.present)
        arrived = {param.target for param in source.offers} - before
        if arrived:
            members = {row.target for row in rows if row.group == name}
            wanted = [param for param in source.offers if param.target in members | arrived]
            added = joined(rows, name, wanted, controls, page)
            rows = _pinned(rows, added, controls, page) if name in pinnedGroups(rows) else added
    return rows, {name: source.present for name, source in sources.items()}


def _pinned(before: list[Row], after: list[Row], controls: list[Control], page: int) -> list[Row]:
    """`after` with its rows that `before` lacks pinned: they joined a pinned group. `before` when they do not fit."""
    result = pin(after, [row for row in after if row not in before], controls, [], page)
    return before if isinstance(result, str) else result


class Joins:
    """The group of an operator is a group whose rows all target that operator, named by its owner path. A par is new
    when the operator did not have it at the check before (`grown`); a par cleared from the group by hand stays out.
    Checked 4 times a second: TouchDesigner has no event for a new par."""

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
