from __future__ import annotations

from midimap.core.actions import ACTION_PARS
from midimap.core.fields import FIELDS, changed
from midimap.td.base.extension import requireExtension
from midimap.td.comp.files import collapse
from midimap.td.comp.pagepars import LED_PARS
from midimap.td.comp.pars import CONTROLS_PAGE
from midimap.td.midimap import MidimapExt
from midimap.td.panel.panel import PanelExt

# Pars that restart the device.
RESTART = ("Active", "Driver", "Inport", "Outport", "Relativeencoders")
# Pars of the panel access: off closes the QR code window.
ACCESS = ("Panelactive", "Panelnetworkaccess")


def onPulse(par: Par) -> None:
    """`Reload` reads the device folders and restarts the device; `Exporttox` writes `midimap.tox`. A par of page `Actions` runs its action as a
    device button does (`Host.act`)."""
    midimap = requireExtension(par.owner, MidimapExt)
    if par.name == "Reload":
        midimap.Reload()
    elif par.name == "Exporttox":
        midimap.Export()
    elif par.name in ACTION_PARS:
        midimap.Host.act(ACTION_PARS[par.name])


def onValueChange(par: Par, prev) -> None:
    """A control par changed: its target was edited, here or anywhere else. Setup pars restart or bind; fields of the
    store go to the host (`core/fields.py`)."""
    midimap = requireExtension(par.owner, MidimapExt)
    if par.page is not None and par.page.name == CONTROLS_PAGE:
        midimap.Flush()
    elif par.name in RESTART:
        midimap.Load(restart=True)
    elif par.name in ACCESS:
        access(par)
    elif par.name == "Panelsecure":
        requireExtension(par.owner.opex("panel"), PanelExt).Certificate.apply()
    elif par.name in FIELDS:
        changed(midimap.Host, par.name)
    elif par.name == "Root":
        midimap.Bind()
    elif par.name in LED_PARS.values():
        midimap.Relight()
    elif par.name == "Mapfile":
        collapse(par)
    elif par.name == "Presetfolder":
        midimap.StartPresets()
    elif par.name == "Devicefolder":
        midimap.Reload()


def access(par: Par) -> None:
    """`Panelactive` or `Panelnetworkaccess` changed: the QR code window closes, the server starts or stops; a field
    of the store (`Panelnetworkaccess`) goes to the host too."""
    panel = requireExtension(par.owner.opex("panel"), PanelExt)
    panel.Share.close()
    panel.Claim()
    if par.name in FIELDS:
        changed(requireExtension(par.owner, MidimapExt).Host, par.name)
