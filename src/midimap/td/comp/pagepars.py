"""Pages `Map` and `Device` of the `midimap` COMP: the map and preset settings, the profile and the LED floors."""
from __future__ import annotations

from typing import TYPE_CHECKING

from midimap.devices.catalog import FLOORS, FOLDER
from midimap.devices.catalog import PROFILE as PROFILE_FILE
from midimap.td.base.params import setIfChanged, sortPage
from midimap.td.comp.help import HELP

if TYPE_CHECKING:
    from midimap.td.base.params import ParamManager

MAP_PAGE = "Map"
DEVICE_PAGE = "Device"
# The par of the LED brightness at position 0 of each kind with an LED on any driver (`Ledminencoder`).
LED_PARS = {kind: f"Ledmin{kind}" for kind in FLOORS}
MAP_PARS = ("Mapfile", "Root", "Page", "Pages", "Layer", "Unbound", "Preset", "Changemarks", "Builtinpars", "Pollalways",
            "Followclosegaps")
DEVICE_PARS = ("Profile", "Relativeencoders", *LED_PARS.values())
# The default map file, relative to the project folder: the working copy of the map, beside the stored states.
MAP_FILE = "presets/_working.map.tsv"
# The profile of the device `Driver` names, in the folder of `midimap.tox` (`devices/<id>/profile.tsv`).
PROFILE = f"me.fileFolder + '/{FOLDER.name}/' + me.par.Driver.eval() + '/{PROFILE_FILE}'"
# The items of the menu `Preset`: the live state and the presets in the folder (`Presets.menu`).
PRESETS = "me.ext.MidimapExt.Presets.menu"


def buildMap(params: ParamManager) -> None:
    """Page `Map`: the map file and the map, then the preset in use, then what Follow and drops offer, each group under
    a separator."""
    page = params.ensurePage(MAP_PAGE, setToCurrent=False)
    ensure = params.ensureParameter
    file = ensure(page, "Mapfile", "File", MAP_FILE, label="Map File", help=HELP["Mapfile"])
    setIfChanged(file, "default", MAP_FILE)
    ensure(page, "Root", "COMP", defaultExpr="parent()", help=HELP["Root"])
    ensure(page, "Page", "Int", 1, min=1, clampMin=True, normMin=1, normMax=8, help=HELP["Page"])
    ensure(page, "Pages", "Int", 1, readOnly=True, help=HELP["Pages"])
    ensure(page, "Layer", "Int", 1, min=1, clampMin=True, normMin=1, normMax=4, help=HELP["Layer"])
    ensure(page, "Unbound", "String", "", readOnly=True, help=HELP["Unbound"])
    ensure(page, "Preset", "String[]", "", menuSource=PRESETS, startSection=True, help=HELP["Preset"])
    ensure(page, "Changemarks", "Toggle", True, label="Change Marks", help=HELP["Changemarks"])
    builtin = ensure(page, "Builtinpars", "Toggle", True, label="Built-in Pars", startSection=True,
                     help=HELP["Builtinpars"])
    ensure(page, "Pollalways", "Toggle", False, label="Poll Always", help=HELP["Pollalways"])
    gaps = ensure(page, "Followclosegaps", "Toggle", True, label="Follow Close Gaps", help=HELP["Followclosegaps"])
    for par in (builtin, gaps):
        setIfChanged(par, "default", True)
    sortPage(page, *MAP_PARS)


def buildDevice(params: ParamManager) -> None:
    """Page `Device`: the profile and the settings of supported devices."""
    page = params.ensurePage(DEVICE_PAGE, setToCurrent=False)
    ensure = params.ensureParameter
    ensure(page, "Profile", "File", defaultExpr=PROFILE, help=HELP["Profile"])
    ensure(page, "Relativeencoders", "Toggle", False, label="Relative Encoders", help=HELP["Relativeencoders"])
    for kind, name in LED_PARS.items():
        ensure(page, name, "Float", FLOORS[kind], label=f"LED Min {kind.capitalize()}", min=0, max=1, clampMin=True,
               clampMax=True, help=HELP[name])
    sortPage(page, *DEVICE_PARS)
