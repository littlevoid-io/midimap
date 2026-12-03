"""Pages `Map` and `Device` of the `midimap` COMP: the map and preset settings, the profile and the LED floors."""
from __future__ import annotations

from functools import partial
from typing import TYPE_CHECKING, Any

import midimap.td.base.td as td
from midimap.core.sections import ALL, MODES
from midimap.core.slots import SEQUENCE
from midimap.core.turns import THRESHOLD, TOGGLE, TURN, Per
from midimap.devices.catalog import LIT
from midimap.td.base.params import setIfChanged, sortPage
from midimap.td.comp.help import HELP

if TYPE_CHECKING:
    from midimap.td.base.params import ParamManager

MAP_PAGE = "Map"
DEVICE_PAGE = "Device"
# The par of the LED brightness at position 0 of each kind with an LED on any built-in driver (`Ledminencoder`).
LED_PARS = {kind: f"Ledmin{kind}" for kind in LIT}
# The pars of page `Map`, a section each: the map, the page and layer shown, the preset, what a control does with a
# value, what an operator maps and how it is laid out, what a group and Follow keep up with.
MAP_SECTIONS = (
    ("Mapfile", "Root", "Unbound"),
    ("Page", "Pages", "Layer"),
    ("Preset", "Changemarks"),
    (TURN, TOGGLE, THRESHOLD, "Undovalues"),
    ("Builtinpars", "Dropoperator", SEQUENCE),
    ("Pollalways", "Followclosegaps"),
)
MAP_PARS = tuple(name for section in MAP_SECTIONS for name in section)
# The first par of each section but the first: it starts under a separator.
MAP_STARTS = tuple(section[0] for section in MAP_SECTIONS[1:])
DEVICE_PARS = ("Devicefolder", "Profile", "Relativeencoders", *LED_PARS.values())
# The default map file, relative to the project folder: the working copy of the map, beside the stored states.
MAP_FILE = "presets/_working.map.tsv"
# The default folder of the project's devices, relative to the project folder (`docs/device.md#device-folders`).
DEVICE_FOLDER = "devices"
# The profile of the device in use (`Driverused`), built-in or of `Devicefolder` (`comp/driver.py`).
PROFILE = "me.ext.MidimapExt.ProfileFile()"
# The default of `Ledmin<kind>`: the floor of the driver in use; 0 where it lights no LED of the kind.
FLOOR = "me.ext.MidimapExt.Support().floors.get({kind!r}, 0.0)"
# The items of the menu `Preset`: the live state and the presets in the folder (`Presets.menu`).
PRESETS = "me.ext.MidimapExt.Presets.menu"


def buildMap(params: ParamManager) -> None:
    """Page `Map` in the sections of `MAP_SECTIONS`, each under a separator."""
    page = params.ensurePage(MAP_PAGE, setToCurrent=False)
    ensure = partial(_sectioned, params)
    file = ensure(page, "Mapfile", "File", MAP_FILE, label="Map File", help=HELP["Mapfile"])
    setIfChanged(file, "default", MAP_FILE)
    ensure(page, "Root", "COMP", defaultExpr="parent()", help=HELP["Root"])
    ensure(page, "Page", "Int", 1, min=1, clampMin=True, normMin=1, normMax=8, help=HELP["Page"])
    ensure(page, "Pages", "Int", 1, readOnly=True, help=HELP["Pages"])
    ensure(page, "Layer", "Int", 1, min=1, clampMin=True, normMin=1, normMax=4, help=HELP["Layer"])
    ensure(page, "Unbound", "String", "", readOnly=True, help=HELP["Unbound"])
    ensure(page, "Preset", "String[]", "", menuSource=PRESETS, help=HELP["Preset"])
    ensure(page, "Changemarks", "Toggle", True, label="Change Marks", help=HELP["Changemarks"])
    ensure(page, "Undovalues", "Toggle", True, label="Undo Values", help=HELP["Undovalues"])
    turn = ensure(page, TURN, "Toggle", True, label="Encoder Steps", help=HELP[TURN])
    for name, label, default in ((TOGGLE, "Encoder Toggle Threshold", Per().toggle),
                                 (THRESHOLD, "Encoder Step Threshold", Per().value)):
        ensure(page, name, "Int", default, label=label, min=1, clampMin=True, normMin=1, normMax=16, help=HELP[name])
    builtin = ensure(page, "Builtinpars", "Toggle", True, label="Built-in Pars", help=HELP["Builtinpars"])
    ensure(page, "Dropoperator", "Menu", ALL, label="Operator Drop", menuNames=list(MODES),
           menuLabels=["All Pars as One Group", "Grouped by Page", "Current Page Only"], help=HELP["Dropoperator"])
    sequence = ensure(page, SEQUENCE, "Toggle", True, label="Drop in Sequence", help=HELP[SEQUENCE])
    ensure(page, "Pollalways", "Toggle", False, label="Poll Always", help=HELP["Pollalways"])
    gaps = ensure(page, "Followclosegaps", "Toggle", True, label="Follow Close Gaps", help=HELP["Followclosegaps"])
    for par in (builtin, gaps, turn, sequence):
        setIfChanged(par, "default", True)
    sortPage(page, *MAP_PARS)


def _sectioned(params: ParamManager, page: Page, name: str, type: Any, default: Any = None, **attributes: Any) -> Par[Any]:
    """`ParamManager.ensureParameter` for a par of page `Map`: under a separator when it starts a section, else not."""
    return params.ensureParameter(page, name, type, default, startSection=name in MAP_STARTS, **attributes)


def buildDevice(params: ParamManager) -> None:
    """Page `Device`: the device folder of the project, the profile and the settings of supported devices. The
    defaults of `Profile` and `Ledmin<kind>` follow the driver in use."""
    page = params.ensurePage(DEVICE_PAGE, setToCurrent=False)
    ensure = params.ensureParameter
    folder = ensure(page, "Devicefolder", "Folder", DEVICE_FOLDER, label="Device Folder", help=HELP["Devicefolder"])
    setIfChanged(folder, "default", DEVICE_FOLDER)
    defaults = {"Profile": PROFILE, **{name: FLOOR.format(kind=kind) for kind, name in LED_PARS.items()}}
    pars = [ensure(page, "Profile", "File", defaultExpr=PROFILE, help=HELP["Profile"])]
    ensure(page, "Relativeencoders", "Toggle", False, label="Relative Encoders", help=HELP["Relativeencoders"])
    pars += [ensure(page, name, "Float", defaultExpr=defaults[name], label=f"LED Min {kind.capitalize()}", min=0,
                    max=1, clampMin=True, clampMax=True, help=HELP[name]) for kind, name in LED_PARS.items()]
    for par in pars:
        setIfChanged(par, "defaultExpr", defaults[par.name])
        setIfChanged(par, "defaultMode", td.ParMode.EXPRESSION)
    sortPage(page, *DEVICE_PARS)
