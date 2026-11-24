"""Layers of the map (`docs/layers.md`): numbered from 1 like pages, layer 1 the base; the Shift bindings on layer
`SHIFTED`. The rows of one layer as edits see them, merged back, the number of layers and a layer step. Which rows
are live on a layer: `pages.composed`."""
from __future__ import annotations

from collections.abc import Iterable

from littlelib.midi.mapper.core.rows import Row


def within(rows: Iterable[Row], layer: int) -> list[Row]:
    """The rows of `layer`, as rows of layer 1: a map of its own for an edit."""
    return [row._replace(layer=1) for row in rows if row.layer == layer]


def joined(rows: list[Row], edited: list[Row], layer: int) -> list[Row]:
    """`rows` with `edited` (rows of layer 1) as the rows of `layer`, layer by layer from 1."""
    every = [row for row in rows if row.layer != layer] + [row._replace(layer=layer) for row in edited]
    return sorted(every, key=lambda row: row.layer)


def layerCount(rows: Iterable[Row]) -> int:
    """The highest layer a row names; 1 without rows on other layers (Shift bindings count as none)."""
    return max([1, *(row.layer for row in rows)])


def stepped(current: int, step: int, layers: int) -> int:
    """The current layer after a step: from 1 to the new layer after the last one, as a pick on the panel."""
    return min(max(current + step, 1), layers + 1)
