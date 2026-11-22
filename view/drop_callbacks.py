from __future__ import annotations

from typing import Any

from littlelib.midi.surface.view.view import ViewExt
from littlelib.utils.extensions.extensions import requireExtension


def onHoverStartGetAccept(comp: PanelCOMP, info: dict[str, Any]) -> bool:
    return requireExtension(parent.View, ViewExt).Drags.hover(info["dragItems"])


def onHoverEnd(comp: PanelCOMP, info: dict[str, Any]) -> None:
    requireExtension(parent.View, ViewExt).Drags.hover(None)


def onDropGetResults(comp: PanelCOMP, info: dict[str, Any]) -> dict[str, Any]:
    drags = requireExtension(parent.View, ViewExt).Drags
    drags.drop(info["dragItems"], comp.panel.dragrollu.val, comp.panel.dragrollv.val)
    return {}
