"""Layers of the map (`docs/layers.md`): the rows of one layer as edits see them, merged back, and the named layers.
Which rows are live on a layer: `pages.composed`."""
from __future__ import annotations

from collections.abc import Iterable

from littlelib.midi.mapper.core.actions import layerName
from littlelib.midi.mapper.core.profile import Control
from littlelib.midi.mapper.core.rows import Row


def within(rows: Iterable[Row], layer: str) -> list[Row]:
    """The rows of `layer` (empty: the base layer), without their layer cell: a map of its own for an edit."""
    return [row._replace(layer="") for row in rows if row.layer == layer]


def joined(rows: list[Row], edited: list[Row], layer: str) -> list[Row]:
    """`rows` with `edited` (rows without a layer cell) as the rows of `layer`. The base rows come first, then the
    rows of each layer in the order of its first row in `rows`."""
    every = [row for row in rows if row.layer != layer] + [row._replace(layer=layer) for row in edited]
    order = list(dict.fromkeys(["", *(row.layer for row in rows), layer]))
    return sorted(every, key=lambda row: order.index(row.layer))


def layerNames(controls: Iterable[Control], rows: Iterable[Row], shown: str = "") -> list[str]:
    """The named layers, each once: those of the profile's defaults, those the rows name (their layer cell, a
    `layer.<name>` target), then `shown`. The base layer has no name."""
    declared = [name for control in controls for layer, target in control.defaults for name in (layer, layerName(target))]
    named = [name for row in rows for name in (row.layer, layerName(row.target))]
    return [name for name in dict.fromkeys([*declared, *named, shown]) if name]
