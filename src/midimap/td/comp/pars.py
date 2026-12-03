"""Custom pars of the `midimap` COMP: page `Midimap` in sections (the primary setup), then pages `Panel`
(`panelpars.py`), `Map` and `Device` (`pagepars.py`), `Actions`, `Controls` (`controls.py`) and `Dev` (`devpars.py`)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from midimap.core.actions import ACTION_PARS, LAYER, PRESET
from midimap.core.spec import ACTIONS
from midimap.core.turns import THRESHOLD, TOGGLE, TURN
from midimap.devices.catalog import AUTOMATIC, BUILTIN
from midimap.td.base.params import (
    orderPages,
    requirePar,
    setIfChanged,
    sortPage,
    sortPages,
)
from midimap.td.comp.devpars import DEV_PAGE, buildDev
from midimap.td.comp.driver import setMenu
from midimap.td.comp.help import HELP
from midimap.td.comp.pagepars import (
    DEVICE_PAGE,
    LED_PARS,
    MAP_PAGE,
    buildDevice,
    buildMap,
)
from midimap.td.comp.panelpars import (
    PANEL_ENABLED,
    PANEL_PAGE,
    START_PARS,
    Ensure,
    buildPanel,
    startPanel,
)

if TYPE_CHECKING:
    from midimap.td.base.params import ParamManager

MIDIMAP_PAGE = "Midimap"
# The read-only pars of the ports open, with their labels: those set, or those found while both are empty.
USED = {"Inportused": "In Port Used", "Outportused": "Out Port Used"}
# Header par of each section of the `Midimap` page: its label and its pars, in order.
SECTIONS: dict[str, tuple[str, tuple[str, ...]]] = {
    "Devicehead": ("Device", ("Active", "Autoreconnect", "Driver", "Inport", "Outport", "Reload", "Status", "Driverused",
                              *USED)),
    "Presetshead": ("Presets", ("Presetfolder",)),
    "Followhead": ("Follow", ("Followselection", "Followedoperator")),
    "Panelhead": ("Panel", START_PARS),
}
SETUP_PARS = tuple(name for header, (_, names) in SECTIONS.items() for name in (header, *names))
# The page of the action pulses (`ACTION_PARS`) under a header that says how to map them, then the COMPs whose pulses
# are actions (`comp/targets.py` `actionOwners`).
ACTIONS_PAGE = "Actions"
ACTIONS_HEADER = "Actionshead"
ACTION_OWNERS = "Actionowners"
CONTROLS_PAGE = "Controls"
PAGES = (MIDIMAP_PAGE, PANEL_PAGE, MAP_PAGE, DEVICE_PAGE, ACTIONS_PAGE, CONTROLS_PAGE, DEV_PAGE)
# Pars that are greyed out while their expression is false: they do nothing then.
# A table on `in_profile` or `in_driver` takes the place of `Profile` or of `Driver` and its settings.
BUILTIN_DRIVER = "me.op('in_driver').numRows == 0"
# What the driver in use supports (`comp/driver.py`).
SUPPORT = "me.ext.MidimapExt.Support()"
ENABLED = {
    "Driver": BUILTIN_DRIVER,
    "Profile": "me.op('in_profile').numRows == 0",
    "Relativeencoders": f"{SUPPORT}.relative and {BUILTIN_DRIVER}",
    **{name: f"{kind!r} in {SUPPORT}.floors and {BUILTIN_DRIVER}" for kind, name in LED_PARS.items()},
    **dict.fromkeys((TOGGLE, THRESHOLD), f"me.par.{TURN}"),
    "Followclosegaps": "me.par.Followselection or me.par.Followedoperator != ''",
    **PANEL_ENABLED,
}
# The default preset folder, relative to the project folder; empty: the project folder.
PRESET_FOLDER = "presets"
# The menus of `Inport` and `Outport`: the MIDI ports TouchDesigner sees, read each time a menu opens.
PORTS = {"Inport": "tdu.ParMenu(sysinfo.MIDIInputs)", "Outport": "tdu.ParMenu(sysinfo.MIDIOutputs)"}


def buildPages(params: ParamManager) -> Page:
    """Pages `Midimap`, `Panel`, `Map`, `Device`, `Actions` and `Dev`, sorted in the order of `PAGES` with `Controls`
    (`controls.py`); returns `Midimap`."""
    page = params.ensurePage(MIDIMAP_PAGE, setToCurrent=False)
    ensure = params.ensureParameter
    for index, (header, (label, _)) in enumerate(SECTIONS.items()):
        ensure(page, header, "Header", label=label, startSection=index > 0)
    _setup(page, ensure)
    startPanel(page, ensure)
    sortPage(page, *SETUP_PARS)
    buildPanel(params)
    buildMap(params)
    buildDevice(params)
    _actions(params)
    buildDev(params)
    for name, expression in ENABLED.items():
        setIfChanged(requirePar(params.ownerComp, name), "enableExpr", expression)
    sortMidimapPages(params.ownerComp)
    return page


def outdated(comp: COMP) -> bool:
    """Whether a par the extension reads at start is missing (a COMP saved before it existed): `Devicefolder`,
    `Driverused`, `Autoreconnect`, `Dropoperator`, `Undovalues`, `Dropinsequence`, `Encodersteps`,
    `Encodertogglethreshold`, `Encoderstepthreshold`, or `auto` in the menu `Driver`. `MidimapExt.onInitTD` then builds the pages first."""
    driver = getattr(comp.par, "Driver", None)
    read = ("Devicefolder", "Driverused", "Autoreconnect", "Dropoperator", "Undovalues", "Dropinsequence",
            "Encodersteps", "Encodertogglethreshold", "Encoderstepthreshold")
    missing = any(getattr(comp.par, name, None) is None for name in read)
    return missing or driver is None or AUTOMATIC not in driver.menuNames


def sortMidimapPages(comp: COMP) -> None:
    """The pages in the order of `PAGES`; pages not made yet are left out."""
    sortPages(comp, *orderPages([str(page.name) for page in comp.customPages], list(PAGES), []))


def _actions(params: ParamManager) -> None:
    """Page `Actions`: a header on how to map the actions, then a pulse par per action (`ACTION_PARS`), labelled as the
    action; the layer and the preset actions start a section. Last, in a section, `Actionowners`."""
    page = params.ensurePage(ACTIONS_PAGE, setToCurrent=False)
    params.ensureParameter(page, ACTIONS_HEADER, "Header", label="Drag onto a panel button to map",
                           help=HELP[ACTIONS_HEADER])
    firsts = {next(action for action in ACTIONS if action.startswith(prefix)) for prefix in (LAYER, PRESET)}
    for name, action in ACTION_PARS.items():
        params.ensureParameter(page, name, "Pulse", label=ACTIONS[action].title(), startSection=action in firsts,
                               help=HELP[name])
    params.ensureParameter(page, ACTION_OWNERS, "OP", "", label="Action Owners", startSection=True,
                           help=HELP[ACTION_OWNERS])
    sortPage(page, ACTIONS_HEADER, *ACTION_PARS, ACTION_OWNERS)


def _setup(page: Page, ensure: Ensure) -> None:
    """The sections `Device`, `Presets` and `Follow` of page `Midimap`."""
    ensure(page, "Active", "Toggle", True, help=HELP["Active"])
    ensure(page, "Autoreconnect", "Toggle", True, label="Auto Reconnect", help=HELP["Autoreconnect"])
    driver = ensure(page, "Driver", "Menu", AUTOMATIC, help=HELP["Driver"])
    setMenu(driver, BUILTIN)
    setIfChanged(driver, "default", AUTOMATIC)
    for name, label in (("Inport", "In Port"), ("Outport", "Out Port")):
        port = ensure(page, name, "String[]", "", label=label, menuSource=PORTS[name], help=HELP[name])
        setIfChanged(port, "default", "")
    ensure(page, "Reload", "Pulse", startSection=True, help=HELP["Reload"])
    ensure(page, "Status", "String", "", readOnly=True, help=HELP["Status"])
    ensure(page, "Driverused", "String", "", readOnly=True, label="Driver Used", help=HELP["Driverused"])
    for name, label in USED.items():
        ensure(page, name, "String", "", readOnly=True, label=label, help=HELP[name])
    folder = ensure(page, "Presetfolder", "Folder", PRESET_FOLDER, label="Preset Folder", help=HELP["Presetfolder"])
    setIfChanged(folder, "default", PRESET_FOLDER)
    ensure(page, "Followselection", "Toggle", False, label="Follow Selection", help=HELP["Followselection"])
    ensure(page, "Followedoperator", "String", "", readOnly=True, label="Followed Operator",
           help=HELP["Followedoperator"])
