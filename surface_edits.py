"""Edits of the map of the `surface` COMP, on the current page. Each one is a step on the undo stack of
TouchDesigner."""
from __future__ import annotations

from typing import TYPE_CHECKING

import littlelib.td as td
from littlelib.midi.surface.surface_automap import settled
from littlelib.midi.surface.surface_edit import assign, clear, remapped, shifted
from littlelib.midi.surface.surface_pages import shown
from littlelib.midi.surface.surface_targets import address, describe, within

if TYPE_CHECKING:
    from littlelib.midi.surface.surface_mapping import Mapping, State
    from littlelib.midi.surface.surface_rows import Row


class Edits:
    def __init__(self, ownerComp: COMP, mapping: Mapping):
        self._comp = ownerComp
        self._map = mapping

    def assign(self, start: str, pars: list[Par], insert: bool = False) -> None:
        """Binds `pars` to `start` and the controls of its kind after it, in place of what is bound there; `insert`
        moves those bindings down instead (nothing happens without room). Pars without a number and pars of the
        surface are left out."""
        before, page, root = self._map.state(), self._map.page(), self._map.root()
        outside = [par for par in pars if not within(self._comp, par.owner)]
        targets = [address(root, par) for par in outside if describe("", par) is not None]
        moves = shifted(self._map.controls, self._map.bound(page), start, len(targets)) if insert else {}
        if moves is None or not targets:
            return
        self._map.auto.remap(moves, page)
        rows = assign(remapped(self._map.rows, moves, page), self._map.controls, start, targets, page)
        self._commit("Map parameter", before, rows)

    def move(self, source: str, control: str, insert: bool = False) -> None:
        """Moves the binding of `source` to `control`, in place of the binding there; `insert` moves the bindings from
        `control` on down instead (nothing happens without room)."""
        before, page = self._map.state(), self._map.page()
        bound = self._map.bound(page)
        moves = shifted(self._map.controls, bound - {source}, control, 1) if insert else {}
        if moves is None or source == control or source not in bound:
            return
        rows = self._map.rows if insert else self._cleared(control, page)
        moves = moves | {source: control}
        self._map.auto.remap(moves, page)
        self._commit("Move binding", before, remapped(rows, moves, page))

    def clear(self, control: str) -> None:
        """Removes the binding of `control`: its rows of the map, or else its auto row."""
        before = self._map.state()
        self._commit("Clear binding", before, self._cleared(control, self._map.page()))

    def automap(self, sources: list[OP], start: str = "", keep: bool = False) -> None:
        """Auto-maps the pars of `sources` from `start` on; a source that is auto-mapped moves there. `keep` writes
        them to the map instead: rows the map has for these pars move to `start` too, in their order."""
        before = self._map.state()
        keys = self._map.auto.add(sources, start, self._map.page())
        rows = self._map.rows
        offered = self._map.offered() if keep else {}
        for group in self._map.auto.items:
            if keep and group.key in keys:
                rows = settled(rows, group, offered[group.key], self._map.controls)
        self._map.auto.remove(keys if keep else [])
        self._map.resolve()
        self._commit("Map operator", before, rows)

    def regroup(self, key: str, start: str) -> None:
        """Moves the auto group `key`: its rows go to `start` and the controls after it, in their order."""
        before = self._map.state()
        self._map.auto.move([key], start, self._map.page())
        self._map.resolve()
        self._commit("Move auto-map", before, self._map.rows)

    def release(self, keys: list[str], keep: bool = False) -> None:
        """Ends the auto groups `keys`. `keep` first writes their rows that no row of the map hides to the map."""
        before = self._map.state()
        rows = list(self._map.rows)
        for group in self._map.auto.items:
            if keep and group.key in keys:
                rows += shown(rows, group)
        self._map.auto.remove(keys)
        self._commit("Save auto-map" if keep else "Remove auto-map", before, rows)

    def _cleared(self, control: str, page: int) -> list[Row]:
        """The rows without the live rows of `control` on `page`. Without such rows its auto row is cleared."""
        rows = clear(self._map.rows, control, page)
        if rows == self._map.rows:
            self._map.auto.clear(control, page)
        return rows

    def _commit(self, name: str, before: State, rows: list[Row]) -> None:
        """Applies an edit; when it changed the map or the groups, undo and redo bring `before` and the result back."""
        after = (rows, self._map.auto.save())
        if after != before:
            td.ui.undo.startBlock(name)
            td.ui.undo.addCallback(self._restore, (before, after))
            td.ui.undo.endBlock()
        self._map.apply(after)

    def _restore(self, isUndo: bool, states: tuple[State, State]) -> None:
        self._map.apply(states[0] if isUndo else states[1])
