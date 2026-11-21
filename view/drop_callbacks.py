from __future__ import annotations

from typing import Any

from littlelib.midi.surface.view.view import ViewExt
from littlelib.utils.extensions.extensions import requireExtension


def onHoverStartGetAccept(comp: PanelCOMP, info: dict[str, Any]) -> bool:
    return requireExtension(parent.View, ViewExt).Hover(info["dragItems"])


def onHoverEnd(comp: PanelCOMP, info: dict[str, Any]) -> None:
    requireExtension(parent.View, ViewExt).Hover(None)


def onDropGetResults(comp: PanelCOMP, info: dict[str, Any]) -> dict[str, Any]:
    requireExtension(parent.View, ViewExt).Drop(info["dragItems"], comp.panel.dragrollu.val, comp.panel.dragrollv.val)
    return {}
