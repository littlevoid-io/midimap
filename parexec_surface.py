from __future__ import annotations

from littlelib.midi.surface.comp.controls import CONTROLS_PAGE
from littlelib.midi.surface.comp.pars import LED_PARS
from littlelib.midi.surface.core.events import Action
from littlelib.midi.surface.core.rows import ACTION_PARS
from littlelib.midi.surface.surface import SurfaceExt
from littlelib.midi.surface.view.view import ViewExt
from littlelib.utils.extensions.extensions import requireExtension

# Pars of the `Surface` page that restart the device, and those that only bind the page again.
RESTART = ("Active", "Driver", "Inport", "Outport", "Relative")
BIND = ("Page", "Root", "Closegaps")
# Pars of the presets that change what the screen map shows.
SHOWN = ("Presetfolder", "Marks")


def onPulse(par: Par) -> None:
    """`Reload` restarts the device. A par of page `Actions` runs its action as a device button does; then the screen
    map gets the state, as a save may change only `differs`."""
    surface = requireExtension(par.owner, SurfaceExt)
    if par.name == "Reload":
        surface.Load(restart=True)
    elif par.name in ACTION_PARS:
        surface.Apply([Action(ACTION_PARS[par.name])])
        requireExtension(par.owner.opex("view"), ViewExt).Send()


def onValueChange(par: Par, prev) -> None:
    """A control par changed: its target was edited, here or anywhere else. Setup pars restart or bind."""
    surface = requireExtension(par.owner, SurfaceExt)
    if par.page is not None and par.page.name == CONTROLS_PAGE:
        surface.Flush()
    elif par.name in RESTART:
        surface.Load(restart=True)
    elif par.name in BIND:
        surface.Bind()
    elif par.name in LED_PARS.values():
        surface.Relight()
    elif par.name == "Mapfile":
        surface.Map.collapse()
    elif par.name == "Preset":
        surface.Undo.commit(surface.Presets.pick(par.eval()))
    elif par.name in SHOWN:
        _show(par, surface)
    elif par.name == "Follow" and not par.eval():
        # Auto-map ends with `Follow`: what was not saved to the map is gone.
        surface.Undo.commit(surface.Groups.release())


def _show(par: Par, surface: SurfaceExt) -> None:
    """`Presetfolder` lists the folder again, `Marks` shows or hides the change marks; then the screen map gets the
    state."""
    if par.name == "Presetfolder":
        surface.Presets.start()
    else:
        surface.Flush()
    requireExtension(par.owner.opex("view"), ViewExt).Send()
