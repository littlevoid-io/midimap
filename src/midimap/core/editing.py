"""Edits of the bindings of the map, on the current page: planned first, then applied as a step on the undo stack of
the host (`undo.py`), or only previewed. Edits of groups: `groups.py`; the rules on the rows: `edit.py`."""
from __future__ import annotations

from typing import TYPE_CHECKING

from midimap.core.colors import fresh, loosened, tinted
from midimap.core.defaults import restored
from midimap.core.edit import (
    assign,
    clear,
    colored,
    curved,
    grouped,
    joined,
    live,
    packed,
    remapped,
    shifted,
    unused,
)
from midimap.core.pinning import joining
from midimap.core.plans import Plan, plan
from midimap.core.rows import pinned

if TYPE_CHECKING:
    from collections.abc import Sequence

    from midimap.core.mapping import Mapping
    from midimap.core.rows import Row


class Edits:
    """Every edit method returns its plan and changes nothing (None: the edit does nothing). `Undo.commit` applies a
    plan; `plans.changed` tells what one would change on a page."""

    def __init__(self, mapping: Mapping):
        self._map = mapping

    def assign(self, start: str, pars: Sequence[object], insert: bool = False) -> Plan | None:
        """Binds the targets of `pars` (`Targets` handles) from `start` on (`place`). Pars without a number and pars of
        midimap are left out."""
        targets = self._map.targets
        outside = [par for par in pars if not self._map.owners.inside(par)]
        named = [name for name, par in zip(targets.names(outside), outside, strict=True)
                 if name is not None and targets.describe("", par) is not None]
        return self.place(start, named, insert)

    def place(self, start: str, targets: list[str], insert: bool = False, name: str = "Map parameter") -> Plan | None:
        """Binds `targets` (parameters or actions) to `start` and the controls of its kind after it, in place of what
        is bound there (also an auto row); `insert` moves those bindings down instead (nothing happens without room).
        Pinned controls are skipped. A target that has a row on the page keeps its cells: its group and color. The new
        rows share one color (`colors`). `name`: the undo step."""
        before, page, pins = self._map.state(), self._map.page(), pinned(self._map.rows)
        moves = shifted(self._map.controls, self._map.bound(page), start, len(targets), pins) if insert else {}
        if moves is None or not targets:
            return None
        self._map.auto.remap(moves, page)
        kept = remapped(self._map.rows, moves, page)
        rows = assign(kept, self._map.controls, start, targets, page)
        added = [row for row in rows if row not in kept]
        for row in added:
            self._map.auto.clear(row.control, page)
        return plan(self._map, name, before, tinted(rows, added, self._map.controls, page))

    def move(self, source: str, control: str, insert: bool = False) -> Plan | None:
        """Moves the binding of `source` to `control`, in place of the binding there; `insert` moves the bindings from
        `control` on down instead (nothing happens without room). Nothing happens when either one is pinned."""
        before, page, pins = self._map.state(), self._map.page(), pinned(self._map.rows)
        bound = self._map.bound(page)
        moves = shifted(self._map.controls, bound - {source}, control, 1, pins) if insert else {}
        if moves is None or source == control or source not in bound or {source, control} & pins:
            return None
        rows = self._map.rows if insert else self._cleared([control], page)
        moves = moves | {source: control}
        self._map.auto.remap(moves, page)
        return plan(self._map, "Move binding", before, remapped(rows, moves, page))

    def pack(self, sources: list[str], control: str) -> Plan | None:
        """Moves the bindings of `sources`, in profile order, to `control` and the controls of its kind after it,
        without gaps and in place of the bindings there; pinned ones stay and are skipped. None when nothing moves."""
        before, page = self._map.state(), self._map.page()
        bound = self._map.bound(page)
        moves = packed(self._map.controls, [source for source in sources if source in bound], control,
                       pinned(self._map.rows))
        if not moves:
            return None
        rows = self._cleared(sorted(set(moves.values()) - set(moves)), page)
        self._map.auto.remap(moves, page)
        return plan(self._map, "Move bindings", before, remapped(rows, moves, page))

    def clear(self, controls: list[str]) -> Plan:
        """Removes the bindings of `controls`: their rows of the map, or else their auto rows."""
        before = self._map.state()
        return plan(self._map, "Clear binding", before, self._cleared(controls, self._map.page()))

    def color(self, controls: list[str], color: str) -> Plan:
        """Sets the color of the rows the map has for `controls` (`rrggbb`; empty: the default color). An auto row
        has none."""
        before = self._map.state()
        return plan(self._map, "Color binding", before, colored(self._map.rows, self._live(controls), color))

    def curve(self, controls: list[str], curve: str) -> Plan:
        """Sets the curve of the rows the map has for `controls` (a name of `core/easing`). An auto row has none."""
        before = self._map.state()
        return plan(self._map, "Curve binding", before, curved(self._map.rows, self._live(controls), curve))

    def gather(self, controls: list[str]) -> Plan:
        """Makes the rows the map has for `controls` a new group (`group1`, `group2`, ...) with one color. Rows of one
        group with rows of no group: those join the group (`edit.joined`), pinned where it is pinned and they fit."""
        before, page = self._map.state(), self._map.page()
        picked = self._live(controls)
        rows = joined(self._map.rows, picked)
        if rows is not None:
            return plan(self._map, "Join group", before, joining(self._map, rows))
        rows = grouped(self._map.rows, picked, unused(self._map.rows))
        members = [row for row in rows if row not in self._map.rows]
        others = [row for row in rows if row not in members]
        color = fresh(others, self._map.controls, {row.control for row in members}, page)
        return plan(self._map, "Group bindings", before, colored(rows, members, color))

    def loosen(self, controls: list[str]) -> Plan:
        """Takes the rows the map has for `controls` out of their groups, each with a color of its own (`colors`)."""
        before, page = self._map.state(), self._map.page()
        rows = loosened(self._map.rows, self._live(controls), self._map.controls, page)
        return plan(self._map, "Ungroup bindings", before, rows)

    def _live(self, controls: list[str]) -> list[Row]:
        """The live rows the map has for `controls` on the current page."""
        page = self._map.page()
        return [row for control in controls for row in live(self._map.rows, control, page)]

    def restore(self, controls: list[str]) -> Plan:
        """Binds each of `controls` that has a default binding (profile) to it on every page, in place of its rows and
        auto rows (`defaults.restored`), on the layer shown. Pinned controls and controls at their default stay."""
        before, rows = self._map.state(), self._map.rows
        after = restored(rows, self._map.controls, controls, self._map.layer())
        for control in {row.control for row in after if row not in rows}:
            self._map.auto.clear(control, None)
        return plan(self._map, "Restore default", before, after)

    def _cleared(self, controls: list[str], page: int) -> list[Row]:
        """The rows without the live rows of `controls` on `page`. Their auto rows are cleared too: no auto row
        waits under a row of the map."""
        rows = self._map.rows
        for control in controls:
            self._map.auto.clear(control, page)
            rows = clear(rows, control, page)
        return rows
