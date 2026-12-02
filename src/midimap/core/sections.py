"""Sections: what a drop maps as groups (`Groups.add`). An operator is one section, one per page of its pars, or
the page its parameter dialog shows (`Dropoperator`); a group of one page is named `<owner path>:<page>`."""
from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from midimap.core.actions import PARAMETER

if TYPE_CHECKING:
    from midimap.core.drops import Dropped
    from midimap.core.mapping import Mapping
    from midimap.core.params import Param

# The menu of midimap: what a dropped operator maps, one of `MODES`.
MODE = "Dropoperator"
# All pars as one group; one group per page; the page the parameter dialog shows.
ALL, PAGES, CURRENT = MODES = ("all", "pages", "current")
# The two other modes of each: with Alt held, with Alt and Shift held.
OTHERS = {ALL: (CURRENT, PAGES), PAGES: (ALL, CURRENT), CURRENT: (ALL, PAGES)}


class Section(NamedTuple):
    """Parameters that map as the group `key`, in their order."""

    key: str
    params: list[Param]


def named(owner: str, page: str) -> str:
    """The name of the group of the pars of `owner` on `page`; empty: of all its pars."""
    return f"{owner}{PARAMETER}{page}" if page else owner


def paged(group: str, owner: str) -> str | None:
    """The page the group name `group` names of the operator `owner`: empty for the group of all its pars; None for
    any other name."""
    if group == owner:
        return ""
    prefix = owner + PARAMETER
    return group[len(prefix):] if group.startswith(prefix) else None


def offers(mapping: Mapping, source: object, page: str = "") -> list[Param]:
    """The parameters the operator `source` offers, in dialog order; with `page`, those on it."""
    targets = mapping.targets
    found = [param for name, par in mapping.owners.offers(source).items()
             if (param := targets.describe(name, par)) is not None]
    return [param for param in found if param.group == page] if page else found


def sections(mapping: Mapping, items: Dropped) -> list[Section]:
    """The groups a drop of `items` maps. Operators: each as `chosen` says. Pars with `alternate` (Alt held): the
    page each sits on; without: none. A page that offers nothing is left out."""
    if not items.sources:
        return _homes(mapping, items.pars) if items.alternate else []
    mode = chosen(mapping, items.alternate)
    return [section for source in items.sources for section in _split(mapping, source, mode)]


def chosen(mapping: Mapping, alternate: int) -> str:
    """What a dropped operator maps (`MODES`): the choice of `Dropoperator`; with `alternate` one of its two other
    modes (`OTHERS`): 1 (Alt held) the first, 2 (Alt and Shift held) the second."""
    mode = mapping.store.choice(MODE)
    mode = mode if mode in MODES else ALL
    return OTHERS[mode][alternate - 1] if alternate else mode


def _split(mapping: Mapping, source: object, mode: str) -> list[Section]:
    owners = mapping.owners
    key = owners.key(source)
    if key is None:
        return []
    if mode == CURRENT:
        page = owners.shown(source)
        params = offers(mapping, source, page)
        return [Section(named(key, page), params)] if params else []
    params = offers(mapping, source)
    if mode == ALL:
        return [Section(key, params)]
    pages = dict.fromkeys(param.group for param in params)
    return [Section(named(key, page), [param for param in params if param.group == page]) for page in pages]


def _homes(mapping: Mapping, pars: list[object]) -> list[Section]:
    """The page of each of `pars`, once, as a section."""
    owners = mapping.owners
    found: dict[str, Section] = {}
    for par in pars:
        home = owners.home(par)
        key = None if home is None else owners.key(home[0])
        if home is None or key is None or named(key, home[1]) in found:
            continue
        found[named(key, home[1])] = Section(named(key, home[1]), offers(mapping, home[0], home[1]))
    return [section for section in found.values() if section.params]
