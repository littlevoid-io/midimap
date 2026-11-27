from __future__ import annotations

from typing import Any

from midimap.base.extension import requireExtension
from midimap.panel.drops import dropped
from midimap.panel.panel import PanelExt


def onHoverStartGetAccept(comp: PanelCOMP, info: dict[str, Any]) -> bool:
    return requireExtension(parent.Panel, PanelExt).Drags.hover(dropped(info["dragItems"]))


def onHoverEnd(comp: PanelCOMP, info: dict[str, Any]) -> None:
    requireExtension(parent.Panel, PanelExt).Drags.hover(None)


def onDropGetResults(comp: PanelCOMP, info: dict[str, Any]) -> dict[str, Any]:
    drags = requireExtension(parent.Panel, PanelExt).Drags
    drags.drop(dropped(info["dragItems"]), comp.panel.dragrollu.val, comp.panel.dragrollv.val)
    return {}
