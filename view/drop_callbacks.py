from __future__ import annotations

from typing import Any

from littlelib.midi.surface.view.view import ViewExt
from littlelib.utils.extensions.extensions import requireExtension


def onHoverStartGetAccept(comp: PanelCOMP, info: dict[str, Any]) -> bool:
    return True


def onHoverEnd(comp: PanelCOMP, info: dict[str, Any]) -> None:
    return


def onDropGetResults(comp: PanelCOMP, info: dict[str, Any]) -> dict[str, Any]:
    requireExtension(parent.View, ViewExt).Drop(info["dragItems"], comp.panel.dragrollu.val, comp.panel.dragrollv.val)
    return {}
