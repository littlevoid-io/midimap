"""Layers of the map (`docs/layers.md`): numbered from 1 like pages, layer 1 the base. The rows of one layer as edits
see them, merged back, and the number of layers. Which rows are live on a layer: `pages.composed`."""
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
    """The highest layer a row names; 1 without rows on other layers."""
    return max((row.layer for row in rows), default=1)
