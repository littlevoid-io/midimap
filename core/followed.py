"""The auto group (`docs/mapping.md`): the pars of the operator the selection follows (`Owners.current`), then those of
the operators nested in it (`Owners.nested`: the folders inside a folder of a page), laid out on free controls."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.mapper.core.automap import (
    Group,
    cleared,
    groupWithoutPage,
    groupWithPageMoved,
    lay,
    retargeted,
)
from littlelib.midi.mapper.core.edit import remapped

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.params import Param
    from littlelib.midi.mapper.core.ports import Owners
    from littlelib.midi.mapper.core.profile import Control
    from littlelib.midi.mapper.core.rows import Row

# The group and its operator (an `Owners` handle; None without one).
Saved = tuple[Group | None, object]


class Followed:
    """In memory: the group ends with the host. The panel saves it to the map or removes it."""

    def __init__(self, owners: Owners):
        self._owners = owners
        self.group: Group | None = None
        self.source: object = None
        # The next layout lays the rows out again from the start.
        self._packed = False
        # Targets the operator offered at the last bind.
        self._offers: tuple[str, ...] = ()

    def groups(self) -> list[Group]:
        return [] if self.group is None else [self.group]

    def save(self) -> Saved:
        return self.group, self.source

    def restore(self, saved: Saved) -> None:
        self.group, self.source = saved

    def track(self, page: int, start: str) -> bool:
        """Maps the current operator (`Owners.current`) in place of the one before: from `start` of `page` on (the
        control selected on the panel), or without one where the group before started. An operator without usable pars
        and the content of the mapper are skipped. True when the operator changed."""
        current = self._owners.current()
        if current is None or current == self.source or not self._offered(current):
            return False
        old = self.group or Group("", "", page)
        self.group, self.source = Group("", start, page) if start else Group("", old.start, old.page), current
        return True

    def move(self, start: str, page: int) -> None:
        """The group starts at `start` of `page`: the next layout lays its rows out again, in the order of the pars."""
        if self.group is not None:
            self.group = self.group._replace(start=start, page=page)
            self.pack()

    def pack(self) -> None:
        """The next layout lays the rows out again from the start of the group, in the order of the pars."""
        self._packed = self.group is not None

    def remove(self) -> None:
        self.group = self.source = None

    def movePage(self, page: int, to: int) -> None:
        if self.group is not None:
            self.group = groupWithPageMoved(self.group, page, to)

    def removePage(self, page: int) -> None:
        if self.group is not None:
            self.group = groupWithoutPage(self.group, page)

    def offers(self) -> dict[str, object]:
        """The pars the operator offers, by target. The group takes the owner path of the operator as its name; it
        ends when the operator is gone."""
        key = None if self.group is None or self.source is None else self._owners.key(self.source)
        if self.group is None or key is None:
            self.remove()
            self._offers = ()
            return {}
        found = self._offered(self.source)
        self.group = self.group._replace(key=key)
        self._offers = tuple(found)
        return found

    def stale(self) -> bool:
        """True when the operator is gone or offers other pars than at the last bind."""
        if self.source is None:
            return False
        return self._owners.key(self.source) is None or tuple(self._offered(self.source)) != self._offers

    def _offered(self, source: object) -> dict[str, object]:
        """The pars `source` offers, then those of each operator nested in it, in its order."""
        owners = [source, *self._owners.nested(source)]
        return {name: par for owner in owners for name, par in self._owners.offers(owner).items()}

    def lay(self, params: list[Param], controls: list[Control], manual: list[Row], compact: bool) -> None:
        """Gives each of `params` a row on a control that `manual` leaves free. `compact`: all of them are laid out
        again from the start, without gaps."""
        if self.group is not None:
            self.group = lay(self.group, params, controls, manual, compact or self._packed)
        self._packed = False

    def retarget(self, moved: dict[str, str]) -> None:
        if self.group is not None:
            self.group = retargeted(self.group, moved)

    def remap(self, moves: dict[str, str], page: int) -> None:
        if self.group is not None:
            self.group = self.group._replace(rows=tuple(remapped(self.group.rows, moves, page)))

    def clear(self, control: str, page: int | None) -> None:
        if self.group is not None:
            self.group = cleared(self.group, control, page)
