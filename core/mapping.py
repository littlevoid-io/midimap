"""The map on its ports (`docs/ports.md`): the targets the rows and the auto group name, and their bindings per page.
The rows, the auto group and the page shown: `state.py`."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.mapper.core.actions import isAction
from littlelib.midi.mapper.core.layers import within
from littlelib.midi.mapper.core.pages import bindings, composed, layered
from littlelib.midi.mapper.core.rows import renamed
from littlelib.midi.mapper.core.state import Rows

if TYPE_CHECKING:
    from collections.abc import Callable

    from littlelib.midi.mapper.core.holds import Holds
    from littlelib.midi.mapper.core.params import Binding, Param
    from littlelib.midi.mapper.core.ports import Owners, Targets
    from littlelib.midi.mapper.core.rows import Row
    from littlelib.midi.mapper.core.storage import Store


class Mapping(Rows):
    """Binds the rows and the auto group: `paged` finds the targets and returns the bindings of every page. Edits:
    `editing.py`."""

    def __init__(self, store: Store, targets: Targets, owners: Owners, changed: Callable[[], None],
                 holds: Callable[[], Holds]):
        super().__init__(store, owners, changed, holds)
        self.targets = targets
        self.owners = owners
        # The handle of every parameter target that is found: of the rows, and of the auto-mapped operator.
        self.found: dict[str, object] = {}
        self.params: dict[str, Param] = {}
        # The renames (old to new) of the last bind, for the preset files.
        self.renames: dict[str, str] = {}

    def retarget(self) -> dict[str, str]:
        """Renames the targets whose par was renamed or moved with its owner, in the rows and in the map table. The
        rows change at once, so the bind that follows names the new paths; a load then finds the table unchanged.
        Returns the renames, old to new."""
        moved = {name: new for name, new in self._names().items() if new is not None}
        self.followed.retarget(moved)
        rows = renamed(self.all, moved)
        if rows != self.all:
            self._write(rows)
        return {old: new for old, new in moved.items() if old != new}

    def moved(self) -> bool:
        """True when a target par is gone or its owner was renamed or moved: a bind is due. The host can miss a rename
        (e.g. a rename of the parent and back); the control that lost its target still flushes."""
        return any(new != name for name, new in self._names().items())

    def _names(self) -> dict[str, str | None]:
        """The name each found target has now, by its name at the find; None: gone."""
        return dict(zip(self.found, self.targets.names(self.found.values()), strict=True))

    def resolve(self) -> dict[str, Param]:
        """Finds the targets and lays out the auto group, without the actions of a source (`Param.action`: Follow maps
        content, not functions); returns what the mapping needs to know of each target."""
        names = {row.target for row in self.all if not isAction(row.target)}
        offers = self.followed.offers()
        self.found = self.targets.find(names) | offers
        self.params = params = {name: param for name, handle in self.found.items()
                                if (param := self.targets.describe(name, handle))}
        wanted = [param for name in offers if (param := params.get(name)) is not None and not param.action]
        self.followed.lay(wanted, self.controls, within(self.all, 1), self.store.flag("Followclosegaps"))
        return params

    def paged(self) -> list[list[Binding]]:
        """Binds the rows again: renames moved targets, finds the targets, sets `Page` and `Pages`. Returns the
        bindings of every page up to the page shown (`[0]`: page 1), on the layer shown."""
        self.renames = self.retarget()
        params = self.resolve()
        page = self.page()
        pages = max(self.pages(), page)
        self.store.pages = pages
        self.store.page = page
        layer, shifted, groups = self.layer(), self.shifted(), self.followed.groups()
        return [bindings(self.all, groups, i, params, self.controls, layer, shifted) for i in range(1, pages + 1)]

    def onLayer(self, page: int) -> list[Row]:
        """The live rows of `page` on the layer shown, base rows that fall through included (`composed`)."""
        return [row for row, _ in composed(self.all, self.followed.groups(), page, self.layer(), self.shifted())]

    def bound(self, page: int) -> set[str]:
        """Controls with a live binding on `page` of the layer shown (rows an edit sees)."""
        return {row.control for row, _ in layered(self.rows, self.auto.groups(), page)}

    def poll(self, selected: list[str]) -> None:
        """Follows the selection while `Followselection` is on, from the first control in profile order of `selected`
        (on the panel), and binds again when the auto-mapped operator changed its pars."""
        start = next((control.name for control in self.controls if control.name in selected), "")
        followed = self.store.flag("Followselection") and self.followed.track(self.page(), start)
        if followed or self.followed.stale():
            self._changed()
