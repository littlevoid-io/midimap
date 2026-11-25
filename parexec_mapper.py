from __future__ import annotations

from littlelib.midi.mapper.comp.files import collapse
from littlelib.midi.mapper.comp.pagepars import LED_PARS
from littlelib.midi.mapper.comp.pars import CONTROLS_PAGE
from littlelib.midi.mapper.core.actions import ACTION_PARS
from littlelib.midi.mapper.core.events import Action
from littlelib.midi.mapper.mapper import MapperExt
from littlelib.midi.mapper.panel.panel import PanelExt
from littlelib.utils.extensions.extensions import requireExtension

# Pars that restart the device, and those that only bind the page again.
RESTART = ("Active", "Driver", "Inport", "Outport", "Relativeencoders")
BIND = ("Page", "Root", "Followclosegaps")
# Pars of the presets, the layer and the panel access that change what the panel shows.
SHOWN = ("Presetfolder", "Changemarks", "Layer", "Panelactive", "Panelnetworkaccess")


def onPulse(par: Par) -> None:
    """`Reload` restarts the device. A par of page `Actions` runs its action as a device button does; then the panel
    gets the state, as a save may change only `differs`."""
    mapper = requireExtension(par.owner, MapperExt)
    if par.name == "Reload":
        mapper.Load(restart=True)
    elif par.name in ACTION_PARS:
        mapper.Apply([Action(ACTION_PARS[par.name])])
        requireExtension(par.owner.opex("panel"), PanelExt).Send()


def onValueChange(par: Par, prev) -> None:
    """A control par changed: its target was edited, here or anywhere else. Setup pars restart or bind."""
    mapper = requireExtension(par.owner, MapperExt)
    if par.page is not None and par.page.name == CONTROLS_PAGE:
        mapper.Flush()
    elif par.name in RESTART:
        mapper.Load(restart=True)
    elif par.name in BIND:
        mapper.Bind()
    elif par.name in LED_PARS.values():
        mapper.Relight()
    elif par.name == "Mapfile":
        collapse(par)
    elif par.name == "Preset":
        mapper.Undo.commit(mapper.Presets.pick(par.eval()))
    elif par.name in SHOWN:
        _show(par, mapper)
    elif par.name == "Followselection" and not par.eval():
        # Follow ends with `Followselection`: what was not saved to the map is gone.
        mapper.Undo.commit(mapper.Groups.release())


def _show(par: Par, mapper: MapperExt) -> None:
    """`Presetfolder` lists the folder again, `Changemarks` shows or hides the change marks, `Layer` binds the page
    on the layer shown, `Panelactive` or `Panelnetworkaccess` off closes the QR code window; then the panel gets the
    state."""
    panel = requireExtension(par.owner.opex("panel"), PanelExt)
    if par.name == "Presetfolder":
        mapper.StartPresets()
    elif par.name == "Changemarks":
        mapper.Flush()
    elif par.name == "Layer":
        mapper.Bind()
    else:
        panel.Share.close()
    panel.Send()
