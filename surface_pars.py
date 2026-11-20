"""Custom pars of the `surface` COMP: page `Surface`, and page `Controls` with one par per control of the profile."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.utils.params.params import sortPage, sortPages

if TYPE_CHECKING:
    from littlelib.midi.surface.surface_profile import Control
    from littlelib.utils.params.params import ParamManager

SETUP_PARS = ("Active", "Driver", "Inport", "Outport", "Profile", "Mapfile", "Root", "Page", "Relative", "Reload",
              "Status", "Missing")
DRIVERS = ("lcxl3", "generic")
CONTROLS_PAGE = "Controls"
PROFILE = "op.LITTLELIB.fileFolder + '/midi/surface/profiles/lcxl3.tsv'"
HELP = {
    "Active": "Off: the device is released (the XL3 leaves DAW mode) and input is ignored.",
    "Driver": "Device protocol. `generic`: any controller by its profile, without feedback.",
    "Inport": "MIDI input port name. XL3: its second port (DAW).",
    "Outport": "MIDI output port name. XL3: its second port (DAW).",
    "Profile": "Device profile (tsv): the controls with kind, grid position, MIDI source and feedback index.",
    "Mapfile": "Map table file (tsv), synced both ways. Empty: the map lives in `table_map`.",
    "Root": "COMP the owner paths of the map targets are relative to.",
    "Page": "Current page of the map.",
    "Relative": "Encoders send ticks instead of positions (XL3). Off: the surface sets their positions.",
    "Reload": "Read the profile and the map again and restart the device.",
    "Status": "Device and table state.",
    "Missing": "Map targets that are not found below `Root`.",
}


def controlPar(control: str) -> str:
    """Name of a control's par on the `Controls` page (`k1` -> `K1`)."""
    return control.capitalize()


def buildPages(params: ParamManager) -> Page:
    """Page `Surface` (first); returns it."""
    page = params.ensurePage("Surface", setToCurrent=False)
    ensure = params.ensureParameter
    ensure(page, "Active", "Toggle", True, help=HELP["Active"])
    ensure(page, "Driver", "Menu", DRIVERS[0], menuNames=list(DRIVERS), menuLabels=["Launch Control XL 3", "Generic"],
           help=HELP["Driver"])
    ensure(page, "Inport", "String", "MIDIIN2 (LCXL3 1 MIDI)", label="MIDI In Port", help=HELP["Inport"])
    ensure(page, "Outport", "String", "MIDIOUT2 (LCXL3 1 MIDI)", label="MIDI Out Port", help=HELP["Outport"])
    ensure(page, "Profile", "File", defaultExpr=PROFILE, help=HELP["Profile"])
    ensure(page, "Mapfile", "File", "", label="Map File", help=HELP["Mapfile"])
    ensure(page, "Root", "COMP", defaultExpr="parent()", help=HELP["Root"])
    ensure(page, "Page", "Int", 1, min=1, clampMin=True, normMin=1, normMax=8, help=HELP["Page"])
    ensure(page, "Relative", "Toggle", False, label="Relative Encoders", help=HELP["Relative"])
    ensure(page, "Reload", "Pulse", help=HELP["Reload"])
    ensure(page, "Status", "String", "", readOnly=True, help=HELP["Status"])
    ensure(page, "Missing", "String", "", readOnly=True, label="Missing Targets", help=HELP["Missing"])
    sortPage(page, *SETUP_PARS)
    return page


def buildControls(params: ParamManager, controls: list[Control]) -> None:
    """One Float par per control on the `Controls` page, in profile order; pars of other controls are removed."""
    page = params.ensurePage(CONTROLS_PAGE, setToCurrent=False)
    names = [controlPar(control.name) for control in controls]
    for par in list(page.pars):
        if par.name not in names:
            par.destroy()
    for name in names:
        params.ensureParameter(page, name, "Float", 0.0)
    sortPage(page, *names)
    sortPages(params.ownerComp, "Surface", CONTROLS_PAGE)
