from __future__ import annotations

from littlelib.midi.surface.view.view import ViewExt
from littlelib.utils.extensions.extensions import requireExtension


def onValueChange(par: Par, prev) -> None:
    """`Page`, `Pages`, `Status`, `Automapped`, `Mode`, `Editdrive` or `Preset` of the surface changed."""
    requireExtension(parent.View, ViewExt).Send()


def onPulse(par: Par) -> None:
    """`Openmap`, `Maprebuild` or `Mapqr` of the surface."""
    view = requireExtension(parent.View, ViewExt)
    if par.name == "Mapqr":
        view.Share.show()
    elif par.name == "Maprebuild":
        view.Rebuild()
    else:
        view.Show()
