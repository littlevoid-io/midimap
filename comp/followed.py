"""The auto group of the `mapper` COMP: the pars of the operator that the selection of the network editor follows."""
from __future__ import annotations

from typing import TYPE_CHECKING

import littlelib.td as td
from littlelib.midi.mapper.comp.targets import address, dialogOrder, ownerPath, within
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
    from littlelib.midi.mapper.core.profile import Control
    from littlelib.midi.mapper.core.rows import Row

# The group and its operator.
Saved = tuple[Group | None, "OP | None"]
# Built-in pages every operator of a family has (SOPs have none): their pars are not offered.
COMMON = {"COMP": ("Extensions", "Common"), "CHOP": ("Common",), "TOP": ("Common",), "POP": ("Common",),
          "DAT": ("Common",), "MAT": ("Common",)}


def offered(comp: COMP, source: OP) -> list[Par]:
    """Pars of `source` a control can drive (enabled, writable, constant), in `dialogOrder`: its custom pars, and
    with `Builtinpars` of `comp` on then its built-in pars off the pages of `COMMON`."""
    common = COMMON.get(source.family, ())
    pars = source.pars("*") if comp.par.Builtinpars.eval() else source.customPars
    usable = [par for par in pars if par.enable and not par.readOnly and par.mode == td.ParMode.CONSTANT
              and par.page is not None and (par.isCustom or par.page.name not in common)]
    return sorted(usable, key=dialogOrder)


class Followed:
    """In memory: the group ends with the extension. The panel saves it to the map or removes it."""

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

    def track(self, page: int, start: str) -> bool:
        """Maps the current operator of the network editor in place of the one before: from `start` of `page` on (the
        control selected on the panel), or without one where the group before started. An operator without usable pars
        and the content of the mapper are skipped. True when the operator changed."""
        current = self._selected()
        if current is None or current == self.source or within(self._comp, current) or not offered(self._comp, current):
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

    def offers(self, root: COMP) -> dict[str, Par]:
        """The pars the operator offers, by target. The group takes the owner path of the operator as its name; it
        ends when the operator is gone."""
        if self.group is None or self.source is None or not self.source.valid:
            self.remove()
            self._offers = ()
            return {}
        found = {address(root, par): par for par in offered(self._comp, self.source)}
        self.group = self.group._replace(key=ownerPath(root, self.source))
        self._offers = tuple(found)
        return found

    def stale(self, root: COMP) -> bool:
        """True when the operator is gone or offers other pars than at the last bind."""
        if self.source is None:
            return False
        return not self.source.valid or tuple(address(root, par) for par in offered(self._comp, self.source)) != self._offers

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

    def _selected(self) -> OP | None:
        """The current operator of the network editor."""
        pane = td.ui.panes.current
        return pane.owner.currentChild if pane is not None and pane.type == td.PaneType.NETWORKEDITOR else None
