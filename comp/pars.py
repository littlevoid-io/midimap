"""Custom pars of the `surface` COMP: page `Surface` in sections, page `Actions`. Page `Controls`: `controls.py`."""
from __future__ import annotations

import secrets
from collections.abc import Callable
from typing import TYPE_CHECKING, Any, get_args

from littlelib.midi.surface.comp.help import HELP
from littlelib.midi.surface.core.protocol import Mode
from littlelib.midi.surface.core.rows import ACTION_PARS, ACTIONS, PRESET
from littlelib.midi.surface.drivers.lcxl3 import LED_MIN, LIT
from littlelib.utils.params.params import requirePar, setIfChanged, sortPage

if TYPE_CHECKING:
    from littlelib.utils.params.params import ParamManager

# The par of the LED brightness at position 0 of each kind with an LED (`Ledminencoder`).
LED_PARS = {kind: f"Ledmin{kind}" for kind in LIT}
# Header par of each section of the `Surface` page: its label and its pars, in order.
SECTIONS: dict[str, tuple[str, tuple[str, ...]]] = {
    "Devicehead": ("Device", ("Active", "Driver", "Inport", "Outport", "Profile", "Relative", *LED_PARS.values(),
                              "Reload", "Status")),
    "Maphead": ("Map", ("Mapfile", "Root", "Page", "Pages", "Missing")),
    "Presethead": ("Presets", ("Presetfolder", "Preset", "Marks")),
    "Autohead": ("Auto-map", ("Follow", "Builtin", "Closegaps", "Pollalways", "Automapped")),
    "Viewhead": ("Screen Map", ("Map", "Mode", "Editdrive", "Showhardwarepositions", "Mapport", "Openmap", "Maprebuild",
                             "Mapkeyed", "Mapkey", "Mapremote", "Mapurl", "Mapqr")),
}
SETUP_PARS = tuple(name for header, (_, names) in SECTIONS.items() for name in (header, *names))
# The page of the action pulses (`ACTION_PARS`).
ACTIONS_PAGE = "Actions"
# Pars that are greyed out while their expression is false: they do nothing then.
# A table on `in_profile` or `in_driver` takes the place of `Profile` or of `Driver` and its settings.
BUILTIN_DRIVER = "me.op('in_driver').numRows == 0"
XL3 = f"me.par.Driver == 'lcxl3' and {BUILTIN_DRIVER}"
ENABLED = {
    "Driver": BUILTIN_DRIVER,
    "Profile": "me.op('in_profile').numRows == 0",
    "Relative": XL3,
    **dict.fromkeys(LED_PARS.values(), XL3),
    "Closegaps": "me.par.Follow or me.par.Automapped != ''",
    "Openmap": "me.par.Map",
    "Mode": "me.par.Map",
    "Editdrive": "me.par.Map and me.par.Mode == 'edit'",
    "Showhardwarepositions": "me.par.Map",
    "Maprebuild": "me.par.Map",
    "Mapkeyed": "me.par.Map",
    "Mapkey": "me.par.Map and me.par.Mapkeyed",
    "Mapremote": "me.par.Map",
    "Mapurl": "me.par.Map and me.par.Mapremote",
    "Mapqr": "me.par.Map and me.par.Mapremote",
}
DRIVERS = ("lcxl3", "generic")
# The modes of the screen map, `edit` (the default) first.
MODES: tuple[Mode, ...] = get_args(Mode)
PROFILE = "op.LITTLELIB.fileFolder + '/midi/surface/profiles/lcxl3.tsv'"
# The last address the Web Server DAT of the view offers: a network address when the machine has one.
# The items of the menu `Preset`: the live state and the presets in the folder (`Presets.menu`).
PRESETS = "me.ext.SurfaceExt.Presets.menu"
# The default preset folder, relative to the project folder; empty: the project folder.
PRESET_FOLDER = "presets"
# The query of an address of the map: the key while one is required.
QUERY = "('?key=' + me.par.Mapkey.eval() if me.par.Mapkeyed else '')"
MAPURL = ("'http://%s:%d/' % (me.op('view').op('webserver').par.localaddress.menuNames[-1], int(me.par.Mapport)) "
          f"+ {QUERY} if me.par.Map and me.par.Mapremote else ''")
Ensure = Callable[..., Any]


def buildPages(params: ParamManager) -> Page:
    """Page `Surface` (first), then page `Actions`; returns `Surface`."""
    page = params.ensurePage("Surface", setToCurrent=False)
    ensure = params.ensureParameter
    for index, (header, (label, _)) in enumerate(SECTIONS.items()):
        ensure(page, header, "Header", label=label, startSection=index > 0)
    _device(page, ensure)
    _map(page, ensure)
    _presets(page, ensure)
    _screen(page, ensure)
    for name, expression in ENABLED.items():
        setIfChanged(requirePar(params.ownerComp, name), "enableExpr", expression)
    sortPage(page, *SETUP_PARS)
    _actions(params)
    return page


def _actions(params: ParamManager) -> None:
    """Page `Actions`: a pulse par per action (`ACTION_PARS`), labelled as the action; the preset actions start a
    section."""
    page = params.ensurePage(ACTIONS_PAGE, setToCurrent=False)
    first = next(action for action in ACTIONS if action.startswith(PRESET))
    for name, action in ACTION_PARS.items():
        params.ensureParameter(page, name, "Pulse", label=ACTIONS[action].title(), startSection=action == first,
                               help=HELP[name])
    sortPage(page, *ACTION_PARS)


def _device(page: Page, ensure: Ensure) -> None:
    ensure(page, "Active", "Toggle", True, help=HELP["Active"])
    ensure(page, "Driver", "Menu", DRIVERS[0], menuNames=list(DRIVERS), menuLabels=["Launch Control XL 3", "Generic"],
           help=HELP["Driver"])
    ensure(page, "Inport", "String", "MIDIIN2 (LCXL3 1 MIDI)", label="MIDI In Port", help=HELP["Inport"])
    ensure(page, "Outport", "String", "MIDIOUT2 (LCXL3 1 MIDI)", label="MIDI Out Port", help=HELP["Outport"])
    ensure(page, "Profile", "File", defaultExpr=PROFILE, help=HELP["Profile"])
    ensure(page, "Relative", "Toggle", False, label="Relative Encoders", help=HELP["Relative"])
    for kind, name in LED_PARS.items():
        ensure(page, name, "Float", LED_MIN, label=f"LED Min {kind.capitalize()}", min=0, max=1, clampMin=True,
               clampMax=True, help=HELP[name])
    ensure(page, "Reload", "Pulse", startSection=True, help=HELP["Reload"])
    ensure(page, "Status", "String", "", readOnly=True, help=HELP["Status"])


def _map(page: Page, ensure: Ensure) -> None:
    """Sections `Map` and `Auto-map`."""
    ensure(page, "Mapfile", "File", "", label="Map File", help=HELP["Mapfile"])
    ensure(page, "Root", "COMP", defaultExpr="parent()", help=HELP["Root"])
    ensure(page, "Page", "Int", 1, min=1, clampMin=True, normMin=1, normMax=8, help=HELP["Page"])
    ensure(page, "Pages", "Int", 1, readOnly=True, help=HELP["Pages"])
    ensure(page, "Missing", "String", "", readOnly=True, label="Missing Targets", help=HELP["Missing"])
    ensure(page, "Follow", "Toggle", False, label="Follow Selection", help=HELP["Follow"])
    ensure(page, "Builtin", "Toggle", False, label="Built-in Pars", help=HELP["Builtin"])
    ensure(page, "Closegaps", "Toggle", False, label="Close Gaps on Par Change", help=HELP["Closegaps"])
    ensure(page, "Pollalways", "Toggle", False, label="Poll Always", help=HELP["Pollalways"])
    ensure(page, "Automapped", "String", "", readOnly=True, label="Auto-mapped", help=HELP["Automapped"])


def _presets(page: Page, ensure: Ensure) -> None:
    folder = ensure(page, "Presetfolder", "Folder", PRESET_FOLDER, label="Preset Folder", help=HELP["Presetfolder"])
    setIfChanged(folder, "default", PRESET_FOLDER)
    ensure(page, "Preset", "String[]", "", menuSource=PRESETS, help=HELP["Preset"])
    ensure(page, "Marks", "Toggle", True, label="Change Marks", help=HELP["Marks"])


def _screen(page: Page, ensure: Ensure) -> None:
    ensure(page, "Map", "Toggle", True, label="Screen Map", help=HELP["Map"])
    ensure(page, "Mode", "Menu", MODES[0], menuNames=list(MODES), menuLabels=[mode.capitalize() for mode in MODES],
           help=HELP["Mode"])
    ensure(page, "Editdrive", "Toggle", True, label="Drive in Edit", help=HELP["Editdrive"])
    ensure(page, "Showhardwarepositions", "Toggle", True, label="Show Hardware Positions", help=HELP["Showhardwarepositions"])
    ensure(page, "Mapport", "Int", 9981, label="Map Port", min=1024, max=65535, clampMin=True, clampMax=True,
           help=HELP["Mapport"])
    ensure(page, "Openmap", "Pulse", label="Open Map", help=HELP["Openmap"])
    ensure(page, "Maprebuild", "Pulse", label="Rebuild Map", help=HELP["Maprebuild"])
    ensure(page, "Mapkeyed", "Toggle", True, label="Require Key", startSection=True, help=HELP["Mapkeyed"])
    key = ensure(page, "Mapkey", "String", "", label="Map Key", help=HELP["Mapkey"])
    if not key.eval():
        key.val = secrets.token_urlsafe(12)
    ensure(page, "Mapremote", "Toggle", False, label="Map From Network", help=HELP["Mapremote"])
    ensure(page, "Mapurl", "String", defaultExpr=MAPURL, readOnly=True, label="Map URL", help=HELP["Mapurl"])
    ensure(page, "Mapqr", "Pulse", label="Map QR Code", help=HELP["Mapqr"])
