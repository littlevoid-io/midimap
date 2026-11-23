"""Custom pars of the `mapper` COMP: page `Mapper` in sections, then pages `Panel` (`panelpars.py`), `Actions` and
`Dev`. Page `Controls`: `controls.py`."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.mapper.comp.help import HELP
from littlelib.midi.mapper.comp.panelpars import (
    PANEL_ENABLED,
    PANEL_PAGE,
    Ensure,
    buildPanel,
)
from littlelib.midi.mapper.core.rows import ACTION_PARS, ACTIONS, PRESET
from littlelib.midi.mapper.drivers.lcxl3 import LED_MIN, LIT
from littlelib.utils.params.params import (
    orderPages,
    requirePar,
    setIfChanged,
    sortPage,
    sortPages,
)

if TYPE_CHECKING:
    from littlelib.utils.params.params import ParamManager

MAPPER_PAGE = "Mapper"
# The par of the LED brightness at position 0 of each kind with an LED (`Ledminencoder`).
LED_PARS = {kind: f"Ledmin{kind}" for kind in LIT}
# Header par of each section of the `Mapper` page: its label and its pars, in order.
SECTIONS: dict[str, tuple[str, tuple[str, ...]]] = {
    "Devicehead": ("Device", ("Active", "Driver", "Inport", "Outport", "Profile", "Relativeencoders",
                              *LED_PARS.values(), "Reload", "Status")),
    "Maphead": ("Map", ("Mapfile", "Root", "Page", "Pages", "Unbound", "Builtinpars", "Pollalways")),
    "Presetshead": ("Presets", ("Presetfolder", "Preset", "Changemarks")),
    "Followhead": ("Follow", ("Followselection", "Followedoperator", "Followclosegaps")),
}
SETUP_PARS = tuple(name for header, (_, names) in SECTIONS.items() for name in (header, *names))
# The page of the action pulses (`ACTION_PARS`), and the page of the tools for work on the module.
ACTIONS_PAGE = "Actions"
DEV_PAGE = "Dev"
CONTROLS_PAGE = "Controls"
PAGES = (MAPPER_PAGE, PANEL_PAGE, CONTROLS_PAGE, ACTIONS_PAGE, DEV_PAGE)
# Pars that are greyed out while their expression is false: they do nothing then.
# A table on `in_profile` or `in_driver` takes the place of `Profile` or of `Driver` and its settings.
BUILTIN_DRIVER = "me.op('in_driver').numRows == 0"
XL3 = f"me.par.Driver == 'lcxl3' and {BUILTIN_DRIVER}"
ENABLED = {
    "Driver": BUILTIN_DRIVER,
    "Profile": "me.op('in_profile').numRows == 0",
    "Relativeencoders": XL3,
    **dict.fromkeys(LED_PARS.values(), XL3),
    "Followclosegaps": "me.par.Followselection or me.par.Followedoperator != ''",
    **PANEL_ENABLED,
    "Rebuildpanel": "me.par.Panelactive",
}
DRIVERS = {"lcxl3": "Launch Control XL 3", "generic": "Generic (no LEDs)"}
PROFILE = "op.LITTLELIB.fileFolder + '/midi/mapper/profiles/lcxl3.tsv'"
# The items of the menu `Preset`: the live state and the presets in the folder (`Presets.menu`).
PRESETS = "me.ext.MapperExt.Presets.menu"
# The default preset folder, relative to the project folder; empty: the project folder.
PRESET_FOLDER = "presets"


def buildPages(params: ParamManager) -> Page:
    """Pages `Mapper`, `Panel`, `Controls` (`controls.py`), `Actions`, `Dev`; returns `Mapper`."""
    page = params.ensurePage(MAPPER_PAGE, setToCurrent=False)
    ensure = params.ensureParameter
    for index, (header, (label, _)) in enumerate(SECTIONS.items()):
        ensure(page, header, "Header", label=label, startSection=index > 0)
    _device(page, ensure)
    _map(page, ensure)
    _presets(page, ensure)
    _follow(page, ensure)
    sortPage(page, *SETUP_PARS)
    buildPanel(params)
    _actions(params)
    dev = params.ensurePage(DEV_PAGE, setToCurrent=False)
    ensure(dev, "Rebuildpanel", "Pulse", label="Rebuild Panel", help=HELP["Rebuildpanel"])
    for name, expression in ENABLED.items():
        setIfChanged(requirePar(params.ownerComp, name), "enableExpr", expression)
    sortMapperPages(params.ownerComp)
    return page


def sortMapperPages(comp: COMP) -> None:
    """The pages in the order of `PAGES`; pages not made yet are left out."""
    sortPages(comp, *orderPages([str(page.name) for page in comp.customPages], list(PAGES), []))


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
    ensure(page, "Driver", "Menu", next(iter(DRIVERS)), menuNames=list(DRIVERS), menuLabels=list(DRIVERS.values()),
           help=HELP["Driver"])
    ensure(page, "Inport", "String", "MIDIIN2 (LCXL3 1 MIDI)", label="In Port", help=HELP["Inport"])
    ensure(page, "Outport", "String", "MIDIOUT2 (LCXL3 1 MIDI)", label="Out Port", help=HELP["Outport"])
    ensure(page, "Profile", "File", defaultExpr=PROFILE, help=HELP["Profile"])
    ensure(page, "Relativeencoders", "Toggle", False, label="Relative Encoders", help=HELP["Relativeencoders"])
    for kind, name in LED_PARS.items():
        ensure(page, name, "Float", LED_MIN, label=f"LED Min {kind.capitalize()}", min=0, max=1, clampMin=True,
               clampMax=True, help=HELP[name])
    ensure(page, "Reload", "Pulse", startSection=True, help=HELP["Reload"])
    ensure(page, "Status", "String", "", readOnly=True, help=HELP["Status"])


def _map(page: Page, ensure: Ensure) -> None:
    ensure(page, "Mapfile", "File", "", label="Map File", help=HELP["Mapfile"])
    ensure(page, "Root", "COMP", defaultExpr="parent()", help=HELP["Root"])
    ensure(page, "Page", "Int", 1, min=1, clampMin=True, normMin=1, normMax=8, help=HELP["Page"])
    ensure(page, "Pages", "Int", 1, readOnly=True, help=HELP["Pages"])
    ensure(page, "Unbound", "String", "", readOnly=True, help=HELP["Unbound"])
    ensure(page, "Builtinpars", "Toggle", False, label="Built-in Pars", help=HELP["Builtinpars"])
    ensure(page, "Pollalways", "Toggle", False, label="Poll Always", help=HELP["Pollalways"])


def _presets(page: Page, ensure: Ensure) -> None:
    folder = ensure(page, "Presetfolder", "Folder", PRESET_FOLDER, label="Preset Folder", help=HELP["Presetfolder"])
    setIfChanged(folder, "default", PRESET_FOLDER)
    ensure(page, "Preset", "String[]", "", menuSource=PRESETS, help=HELP["Preset"])
    ensure(page, "Changemarks", "Toggle", True, label="Change Marks", help=HELP["Changemarks"])


def _follow(page: Page, ensure: Ensure) -> None:
    ensure(page, "Followselection", "Toggle", False, label="Follow Selection", help=HELP["Followselection"])
    ensure(page, "Followedoperator", "String", "", readOnly=True, label="Followed Operator",
           help=HELP["Followedoperator"])
    ensure(page, "Followclosegaps", "Toggle", False, label="Close Gaps", help=HELP["Followclosegaps"])
