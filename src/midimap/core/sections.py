"""Sections: what a drop maps as groups (`Groups.add`). An operator is one section, or one per page of its pars; a
group of one page is named `<owner path>:<page>`."""
from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from midimap.core.actions import PARAMETER

if TYPE_CHECKING:
    from midimap.core.drops import Dropped
    from midimap.core.mapping import Mapping
    from midimap.core.params import Param

# The toggle of midimap: a dropped operator maps as one group per page.
PAGES = "Grouppages"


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
    """The groups a drop of `items` maps. Operators: each as one group, with `Grouppages` on as one per page.
    `alternate` (Alt held) maps one page alone: of an operator the page its parameter dialog shows, of a par the page
    it sits on. Pars without `alternate`: none. A page that offers nothing is left out."""
    if not items.sources:
        return _homes(mapping, items.pars) if items.alternate else []
    return [section for source in items.sources for section in _split(mapping, source, items.alternate)]


def _split(mapping: Mapping, source: object, alternate: bool) -> list[Section]:
    owners = mapping.owners
    key = owners.key(source)
    if key is None:
        return []
    if alternate:
        page = owners.shown(source)
        params = offers(mapping, source, page)
        return [Section(named(key, page), params)] if params else []
    params = offers(mapping, source)
    if not mapping.store.flag(PAGES):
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
