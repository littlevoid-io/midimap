from __future__ import annotations

from littlelib.midi.mapper.comp.files import collapse
from littlelib.midi.mapper.comp.pagepars import LED_PARS
from littlelib.midi.mapper.comp.pars import CONTROLS_PAGE
from littlelib.midi.mapper.core.actions import ACTION_PARS
from littlelib.midi.mapper.core.fields import FIELDS, changed
from littlelib.midi.mapper.mapper import MapperExt
from littlelib.midi.mapper.panel.panel import PanelExt
from littlelib.utils.extensions.extensions import requireExtension

# Pars that restart the device.
RESTART = ("Active", "Driver", "Inport", "Outport", "Relativeencoders")
# Pars of the panel access: off closes the QR code window.
ACCESS = ("Panelactive", "Panelnetworkaccess")


def onPulse(par: Par) -> None:
    """`Reload` restarts the device; `Exporttox` writes `midimap.tox`. A par of page `Actions` runs its action as a
    device button does (`Host.act`)."""
    mapper = requireExtension(par.owner, MapperExt)
    if par.name == "Reload":
        mapper.Load(restart=True)
    elif par.name == "Exporttox":
        mapper.Export()
    elif par.name in ACTION_PARS:
        mapper.Host.act(ACTION_PARS[par.name])


def onValueChange(par: Par, prev) -> None:
    """A control par changed: its target was edited, here or anywhere else. Setup pars restart or bind; fields of the
    store go to the host (`core/fields.py`)."""
    mapper = requireExtension(par.owner, MapperExt)
    if par.page is not None and par.page.name == CONTROLS_PAGE:
        mapper.Flush()
    elif par.name in RESTART:
        mapper.Load(restart=True)
    elif par.name in FIELDS:
        changed(mapper.Host, par.name)
    elif par.name == "Root":
        mapper.Bind()
    elif par.name in LED_PARS.values():
        mapper.Relight()
    elif par.name == "Mapfile":
        collapse(par)
    elif par.name == "Presetfolder":
        mapper.StartPresets()
    elif par.name in ACCESS:
        panel = requireExtension(par.owner.opex("panel"), PanelExt)
        panel.Share.close()
        panel.Claim()
