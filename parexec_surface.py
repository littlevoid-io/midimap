from __future__ import annotations

from littlelib.midi.surface.surface import SurfaceExt
from littlelib.midi.surface.surface_pars import CONTROLS_PAGE
from littlelib.utils.extensions.extensions import requireExtension

# Pars of the `Surface` page that restart the device, and those that only bind the page again.
RESTART = ("Active", "Driver", "Inport", "Outport", "Relative")
BIND = ("Page", "Root", "Closegaps")


def onPulse(par: Par) -> None:
    if par.name == "Reload":
        requireExtension(par.owner, SurfaceExt).Load(restart=True)


def onValueChange(par: Par, prev) -> None:
    """A control par changed: its target was edited, here or anywhere else. Setup pars restart or bind."""
    surface = requireExtension(par.owner, SurfaceExt)
    if par.page is not None and par.page.name == CONTROLS_PAGE:
        surface.Flush()
    elif par.name in RESTART:
        surface.Load(restart=True)
    elif par.name in BIND:
        surface.Bind()
