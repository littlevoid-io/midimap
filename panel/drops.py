"""Items of TouchDesigner dragged over the panel COMP and dropped on it, as the handles the host plans with
(`core/drops.py`): pars and operators."""
from __future__ import annotations

from typing import Any

import littlelib.midi.mapper.base.td as td
from littlelib.midi.mapper.core.drops import Dropped


def droppedPars(item: Any) -> list[Par]:
    """The pars of a dropped item: a parameter arrives as a ParGroup. Anything else: none."""
    if isinstance(item, td.ParGroup):
        return list(item)
    return [item] if isinstance(item, td.Par) else []


def dropped(items: list[Any]) -> Dropped | None:
    """The pars and operators among `items`; None without any."""
    pars: list[object] = [par for item in items for par in droppedPars(item)]
    sources: list[object] = [item for item in items if isinstance(item, td.OP)]
    return Dropped(pars, sources) if pars or sources else None
