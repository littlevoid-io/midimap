"""Edits of the bindings of the map of the `surface` COMP, on the current page: planned first, then applied as a step
on the undo stack of TouchDesigner, or only previewed. Edits of groups: `comp/groups.py`."""
from __future__ import annotations

from typing import TYPE_CHECKING

import littlelib.td as td
from littlelib.midi.surface.comp.plans import Plan, plan
from littlelib.midi.surface.comp.targets import address, describe, within
from littlelib.midi.surface.core.colors import fresh, loosened, tinted
from littlelib.midi.surface.core.edit import (
    assign,
    clear,
    colored,
    grouped,
    live,
    packed,
    remapped,
    shifted,
    unused,
)

if TYPE_CHECKING:
    from littlelib.midi.surface.comp.mapping import Mapping, State
    from littlelib.midi.surface.core.rows import Row


class Edits:
    """Every edit method returns its plan and changes nothing (None: the edit does nothing). `commit` applies a plan;
    `plans.changed` tells what one would change on a page."""

    def __init__(self, ownerComp: COMP, mapping: Mapping):
        self._comp = ownerComp
        self._map = mapping

    def assign(self, start: str, pars: list[Par], insert: bool = False) -> Plan | None:
        """Binds `pars` to `start` and the controls of its kind after it, in place of what is bound there; `insert`
        moves those bindings down instead (nothing happens without room). The new rows share one color (`colors`).
        Pars without a number and pars of the surface are left out."""
        before, page, root = self._map.state(), self._map.page(), self._map.root()
        outside = [par for par in pars if not within(self._comp, par.owner)]
        targets = [address(root, par) for par in outside if describe("", par) is not None]
        moves = shifted(self._map.controls, self._map.bound(page), start, len(targets)) if insert else {}
        if moves is None or not targets:
            return None
        self._map.auto.remap(moves, page)
        kept = remapped(self._map.rows, moves, page)
        rows = assign(kept, self._map.controls, start, targets, page)
        added = [row for row in rows if row not in kept]
        return plan(self._map, "Map parameter", before, tinted(rows, added, self._map.controls, page))

    def move(self, source: str, control: str, insert: bool = False) -> Plan | None:
        """Moves the binding of `source` to `control`, in place of the binding there; `insert` moves the bindings from
        `control` on down instead (nothing happens without room)."""
        before, page = self._map.state(), self._map.page()
        bound = self._map.bound(page)
        moves = shifted(self._map.controls, bound - {source}, control, 1) if insert else {}
        if moves is None or source == control or source not in bound:
            return None
        rows = self._map.rows if insert else self._cleared([control], page)
        moves = moves | {source: control}
        self._map.auto.remap(moves, page)
        return plan(self._map, "Move binding", before, remapped(rows, moves, page))

    def pack(self, sources: list[str], control: str) -> Plan | None:
        """Moves the bindings of `sources`, in profile order, to `control` and the controls of its kind after it,
        without gaps and in place of the bindings there. None when nothing moves."""
        before, page = self._map.state(), self._map.page()
        bound = self._map.bound(page)
        moves = packed(self._map.controls, [source for source in sources if source in bound], control)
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

    def gather(self, controls: list[str]) -> Plan:
        """Makes the rows the map has for `controls` a new group (`group1`, `group2`, ...) with one color."""
        before, page = self._map.state(), self._map.page()
        picked = self._live(controls)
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

    def _cleared(self, controls: list[str], page: int) -> list[Row]:
        """The rows without the live rows of `controls` on `page`. A control without such rows: its auto row is
        cleared."""
        rows = self._map.rows
        for control in controls:
            kept = clear(rows, control, page)
            if kept == rows:
                self._map.auto.clear(control, page)
            rows = kept
        return rows

    def commit(self, planned: Plan | None) -> None:
        """Applies `planned`. When it changes the map or the auto group, undo and redo bring both states back."""
        if planned is None:
            return
        if planned.after != planned.before:
            td.ui.undo.startBlock(planned.name)
            td.ui.undo.addCallback(self._restore, (planned.before, planned.after))
            td.ui.undo.endBlock()
        self._map.apply(planned.after)

    def _restore(self, isUndo: bool, states: tuple[State, State]) -> None:
        self._map.apply(states[0] if isUndo else states[1])
