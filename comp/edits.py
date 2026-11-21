"""Edits of the map of the `surface` COMP, on the current page: planned first, then applied as a step on the undo
stack of TouchDesigner, or only previewed."""
from __future__ import annotations

from typing import TYPE_CHECKING

import littlelib.td as td
from littlelib.midi.surface.comp.followed import offered
from littlelib.midi.surface.comp.plans import Plan
from littlelib.midi.surface.comp.targets import (
    address,
    describe,
    dialogOrder,
    find,
    ownerPath,
    within,
)
from littlelib.midi.surface.core.automap import Group, settled
from littlelib.midi.surface.core.edit import assign, clear, remapped, shifted
from littlelib.midi.surface.core.pages import shown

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
        moves those bindings down instead (nothing happens without room). Pars without a number and pars of the
        surface are left out."""
        before, page, root = self._map.state(), self._map.page(), self._map.root()
        outside = [par for par in pars if not within(self._comp, par.owner)]
        targets = [address(root, par) for par in outside if describe("", par) is not None]
        moves = shifted(self._map.controls, self._map.bound(page), start, len(targets)) if insert else {}
        if moves is None or not targets:
            return None
        self._map.auto.remap(moves, page)
        rows = assign(remapped(self._map.rows, moves, page), self._map.controls, start, targets, page)
        return self._plan("Map parameter", before, rows)

    def move(self, source: str, control: str, insert: bool = False) -> Plan | None:
        """Moves the binding of `source` to `control`, in place of the binding there; `insert` moves the bindings from
        `control` on down instead (nothing happens without room)."""
        before, page = self._map.state(), self._map.page()
        bound = self._map.bound(page)
        moves = shifted(self._map.controls, bound - {source}, control, 1) if insert else {}
        if moves is None or source == control or source not in bound:
            return None
        rows = self._map.rows if insert else self._cleared(control, page)
        moves = moves | {source: control}
        self._map.auto.remap(moves, page)
        return self._plan("Move binding", before, remapped(rows, moves, page))

    def clear(self, control: str) -> Plan:
        """Removes the binding of `control`: its rows of the map, or else its auto row."""
        before = self._map.state()
        return self._plan("Clear binding", before, self._cleared(control, self._map.page()))

    def group(self, sources: list[OP], start: str = "") -> Plan:
        """Writes the pars each of `sources` offers to the map from `start` on, as a group named by the owner path of
        the operator, in the order of its pars. Rows the map has for these pars move there too. The content of the
        surface is left out."""
        before, root, page = self._map.state(), self._map.root(), self._map.page()
        rows = self._map.rows
        for source in sources:
            pars = [] if within(self._comp, source) else offered(source)
            params = [param for par in pars if (param := describe(address(root, par), par)) is not None]
            rows = settled(rows, Group(ownerPath(root, source), start, page), params, self._map.controls)
        return self._plan("Map operator", before, rows)

    def regroup(self, name: str, start: str) -> Plan:
        """Moves the group `name` of the map: its rows go to `start` and the controls after it, in the order of the
        parameter dialog of their operator (rows moved by hand are back in that order). Rows whose target is missing
        stay."""
        before, root = self._map.state(), self._map.root()
        targets = {row.target for row in self._map.rows if row.group == name}
        found = [(target, par) for target in targets if (par := find(root, target)) is not None]
        found.sort(key=lambda item: dialogOrder(item[1]))
        params = [param for target, par in found if (param := describe(target, par)) is not None]
        group = Group(name, start, self._map.page())
        return self._plan("Move group", before, settled(self._map.rows, group, params, self._map.controls))

    def remove(self, name: str) -> Plan:
        """Removes the rows of the group `name` from the map."""
        before = self._map.state()
        return self._plan("Remove group", before, [row for row in self._map.rows if row.group != name])

    def restart(self, start: str) -> Plan:
        """Moves the auto group: its rows go to `start` and the controls after it, in the order of the pars."""
        before = self._map.state()
        self._map.auto.move(start, self._map.page())
        self._map.resolve()
        return self._plan("Move auto-map", before, self._map.rows)

    def release(self, keep: bool = False) -> Plan:
        """Ends the auto group. `keep` first writes its rows that no row of the map hides to the map, as a group."""
        before = self._map.state()
        rows = list(self._map.rows)
        for group in self._map.auto.groups():
            rows += shown(rows, group) if keep else []
        self._map.auto.remove()
        return self._plan("Save auto-map" if keep else "Remove auto-map", before, rows)

    def _cleared(self, control: str, page: int) -> list[Row]:
        """The rows without the live rows of `control` on `page`. Without such rows its auto row is cleared."""
        rows = clear(self._map.rows, control, page)
        if rows == self._map.rows:
            self._map.auto.clear(control, page)
        return rows

    def commit(self, plan: Plan | None) -> None:
        """Applies `plan`. When it changes the map or the auto group, undo and redo bring both states back."""
        if plan is None:
            return
        if plan.after != plan.before:
            td.ui.undo.startBlock(plan.name)
            td.ui.undo.addCallback(self._restore, (plan.before, plan.after))
            td.ui.undo.endBlock()
        self._map.apply(plan.after)

    def _plan(self, name: str, before: State, rows: list[Row]) -> Plan:
        """The plan from `before` to `rows` with the auto group as the edit left it. The auto group is put back."""
        after = (rows, self._map.auto.save())
        self._map.auto.restore(before[1])
        return Plan(name, before, after)

    def _restore(self, isUndo: bool, states: tuple[State, State]) -> None:
        self._map.apply(states[0] if isUndo else states[1])
