from __future__ import annotations

from littlelib.midi.surface.view.view import ViewExt
from littlelib.utils.extensions.extensions import requireExtension


def onValueChange(par: Par, prev) -> None:
    """`Page`, `Pages`, `Status` or `Automapped` of the surface changed."""
    requireExtension(parent.View, ViewExt).Send()


def onPulse(par: Par) -> None:
    """`Openmap` of the surface."""
    requireExtension(parent.View, ViewExt).Show()
