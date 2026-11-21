"""Auto groups of the `surface` COMP: the operators they map and the pars those offer."""
from __future__ import annotations

import littlelib.td as td
from littlelib.midi.surface.surface_automap import Group, cleared, retargeted
from littlelib.midi.surface.surface_edit import remapped
from littlelib.midi.surface.surface_rows import Row
from littlelib.midi.surface.surface_targets import address, within

# Groups, the operator of each by key, and the key of the group that follows the selection.
Saved = tuple[tuple[Group, ...], dict[str, "OP"], str]


def offered(source: OP) -> list[Par]:
    """Pars of `source` a control can drive: custom, enabled, writable, constant."""
    return [par for par in source.customPars if par.enable and not par.readOnly and par.mode == td.ParMode.CONSTANT]


class Groups:
    """The auto groups, earlier first, and the operator of each. In memory: they end with the extension."""

    def __init__(self, ownerComp: COMP):
        self._comp = ownerComp
        self.items: list[Group] = []
        # Keys of the groups to lay out again from their start at the next layout.
        self.packed: set[str] = set()
        self._sources: dict[str, OP] = {}
        self._followed = ""
        # Targets each group offered at the last bind, by key.
        self._offers: dict[str, tuple[str, ...]] = {}

    def rows(self) -> list[Row]:
        return [row for group in self.items for row in group.rows]

    def labels(self) -> dict[str, str]:
        """Name of the operator of each group, by key."""
        return {group.key: self._sources[group.key].name for group in self.items}

    def save(self) -> Saved:
        return tuple(self.items), dict(self._sources), self._followed

    def restore(self, saved: Saved) -> None:
        self.items, self._sources, self._followed = list(saved[0]), dict(saved[1]), saved[2]

    def add(self, sources: list[OP], start: str, page: int) -> list[str]:
        """A group from `start` of `page` on for each source that offers pars and is not part of the surface. The
        group a source has moves there. Returns the keys."""
        found = {str(source.id): source for source in sources if self._usable(source)}
        self.items += [Group(key) for key in found if key not in self._sources]
        self._sources |= found
        self.move(list(found), start, page)
        return list(found)

    def move(self, keys: list[str], start: str, page: int) -> None:
        """The groups `keys` start at `start` of `page`: the next layout lays their rows out again, in their order."""
        self.items = [group._replace(start=start, page=page) if group.key in keys else group for group in self.items]
        self.packed |= {group.key for group in self.items if group.key in keys}

    def remove(self, keys: list[str]) -> None:
        self.items = [group for group in self.items if group.key not in keys]
        self._sources = {key: source for key, source in self._sources.items() if key not in keys}
        self._followed = "" if self._followed in keys else self._followed
        self.packed -= set(keys)

    def follow(self, page: int) -> bool:
        """Maps the current operator of the network editor in place of the one followed before (where that group
        starts; without one: on `page`). True when the groups changed."""
        current = self._selected()
        if current is None or str(current.id) in self._sources:
            return False
        old = next((group for group in self.items if group.key == self._followed), Group("", "", page))
        self.remove([self._followed])
        self._followed = "".join(self.add([current], old.start, old.page))
        return True

    def offers(self, root: COMP) -> dict[str, dict[str, Par]]:
        """The pars each group offers, by key and target. Groups of operators that are gone end here."""
        self.remove([key for key, source in self._sources.items() if not source.valid])
        found = {key: {address(root, par): par for par in offered(source)} for key, source in self._sources.items()}
        self._offers = {key: tuple(pars) for key, pars in found.items()}
        return found

    def stale(self, root: COMP) -> bool:
        """True when an operator is gone or offers other pars than at the last bind."""
        return any(not source.valid or tuple(address(root, par) for par in offered(source)) != self._offers.get(key)
                   for key, source in self._sources.items())

    def retarget(self, moved: dict[str, str]) -> None:
        self.items = [retargeted(group, moved) for group in self.items]

    def remap(self, moves: dict[str, str], page: int) -> None:
        self.items = [group._replace(rows=tuple(remapped(group.rows, moves, page))) for group in self.items]

    def clear(self, control: str, page: int) -> None:
        self.items = [cleared(group, control, page) for group in self.items]

    def _usable(self, source: OP) -> bool:
        return not within(self._comp, source) and bool(offered(source))

    def _selected(self) -> OP | None:
        """The current operator of the network editor."""
        pane = td.ui.panes.current
        return pane.owner.currentChild if pane is not None and pane.type == td.PaneType.NETWORKEDITOR else None
