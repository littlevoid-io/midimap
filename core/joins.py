"""Joins: the pars an operator gets after it has a group in the map join that group."""
from __future__ import annotations

from typing import NamedTuple

from littlelib.midi.surface.core.automap import joined
from littlelib.midi.surface.core.params import Param
from littlelib.midi.surface.core.pins import pin, pinnedGroups
from littlelib.midi.surface.core.profile import Control
from littlelib.midi.surface.core.rows import Row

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
    enabled, or a built-in par when `Builtin` goes on, joins no group. A source new to `known` adds none. A par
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
