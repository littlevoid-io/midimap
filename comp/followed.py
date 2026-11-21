"""The auto group of the `surface` COMP: the pars of the operator that the selection of the network editor follows."""
from __future__ import annotations

from typing import TYPE_CHECKING

import littlelib.td as td
from littlelib.midi.surface.comp.targets import address, ownerPath, within
from littlelib.midi.surface.core.automap import Group, cleared, lay, retargeted
from littlelib.midi.surface.core.edit import remapped

if TYPE_CHECKING:
    from littlelib.midi.surface.core.params import Param
    from littlelib.midi.surface.core.profile import Control
    from littlelib.midi.surface.core.rows import Row

# The group and its operator.
Saved = tuple[Group | None, "OP | None"]


def offered(source: OP) -> list[Par]:
    """Pars of `source` a control can drive: custom, enabled, writable, constant."""
    return [par for par in source.customPars if par.enable and not par.readOnly and par.mode == td.ParMode.CONSTANT]


class Followed:
    """In memory: the group ends with the extension. The screen map saves it to the map or removes it."""

    def __init__(self, ownerComp: COMP):
        self._comp = ownerComp
        self.group: Group | None = None
        self.source: OP | None = None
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

    def track(self, page: int) -> bool:
        """Maps the current operator of the network editor in place of the one before, where that group starts
        (without one: on `page`). An operator without usable pars and the content of the surface are skipped.
        True when the operator changed."""
        current = self._selected()
        if current is None or current == self.source or within(self._comp, current) or not offered(current):
            return False
        old = self.group or Group("", "", page)
        self.group, self.source = Group("", old.start, old.page), current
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

    def offers(self, root: COMP) -> dict[str, Par]:
        """The pars the operator offers, by target. The group takes the owner path of the operator as its name; it
        ends when the operator is gone."""
        if self.group is None or self.source is None or not self.source.valid:
            self.remove()
            self._offers = ()
            return {}
        found = {address(root, par): par for par in offered(self.source)}
        self.group = self.group._replace(key=ownerPath(root, self.source))
        self._offers = tuple(found)
        return found

    def stale(self, root: COMP) -> bool:
        """True when the operator is gone or offers other pars than at the last bind."""
        if self.source is None:
            return False
        return not self.source.valid or tuple(address(root, par) for par in offered(self.source)) != self._offers

    def lay(self, params: list[Param], controls: list[Control], manual: list[Row]) -> None:
        """Gives each of `params` a row on a control that `manual` leaves free."""
        if self.group is not None:
            self.group = lay(self.group, params, controls, manual, self._packed)
        self._packed = False

    def retarget(self, moved: dict[str, str]) -> None:
        if self.group is not None:
            self.group = retargeted(self.group, moved)

    def remap(self, moves: dict[str, str], page: int) -> None:
        if self.group is not None:
            self.group = self.group._replace(rows=tuple(remapped(self.group.rows, moves, page)))

    def clear(self, control: str, page: int) -> None:
        if self.group is not None:
            self.group = cleared(self.group, control, page)

    def _selected(self) -> OP | None:
        """The current operator of the network editor."""
        pane = td.ui.panes.current
        return pane.owner.currentChild if pane is not None and pane.type == td.PaneType.NETWORKEDITOR else None
