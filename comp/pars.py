"""Custom pars of the `surface` COMP: page `Surface` in sections, and page `Controls` with one par per control of the
profile, in sections by kind and row."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from littlelib.midi.surface.comp.help import HELP
from littlelib.midi.surface.drivers.lcxl3 import LED_MIN, LIT
from littlelib.utils.params.params import requirePar, setIfChanged, sortPage, sortPages

if TYPE_CHECKING:
    from littlelib.midi.surface.core.profile import Control
    from littlelib.utils.params.params import ParamManager

# The par of the LED brightness at position 0 of each kind with an LED (`Ledminencoder`).
LED_PARS = {kind: f"Ledmin{kind}" for kind in LIT}
# Header par of each section of the `Surface` page: its label and its pars, in order.
SECTIONS: dict[str, tuple[str, tuple[str, ...]]] = {
    "Devicehead": ("Device", ("Active", "Driver", "Inport", "Outport", "Profile", "Relative", *LED_PARS.values(),
                              "Reload", "Status")),
    "Maphead": ("Map", ("Mapfile", "Root", "Page", "Pages", "Missing")),
    "Autohead": ("Auto-map", ("Follow", "Builtin", "Closegaps", "Pollalways", "Automapped")),
    "Viewhead": ("Screen Map", ("Map", "Mapport", "Openmap", "Maprebuild", "Mapremote", "Mapurl", "Mapqr")),
}
SETUP_PARS = tuple(name for header, (_, names) in SECTIONS.items() for name in (header, *names))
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
    "Maprebuild": "me.par.Map",
    "Mapremote": "me.par.Map",
    "Mapurl": "me.par.Map and me.par.Mapremote",
    "Mapqr": "me.par.Map and me.par.Mapremote",
}
DRIVERS = ("lcxl3", "generic")
CONTROLS_PAGE = "Controls"
KINDS = {"encoder": "Encoders", "fader": "Faders", "button": "Buttons"}
PROFILE = "op.LITTLELIB.fileFolder + '/midi/surface/profiles/lcxl3.tsv'"
# The last address the Web Server DAT of the view offers: a network address when the machine has one.
MAPURL = ("'http://%s:%d/?key=%s' % (me.op('view').op('webserver').par.localaddress.menuNames[-1], "
          "int(me.par.Mapport), me.op('view').par.Key) if me.par.Map and me.par.Mapremote else ''")
Ensure = Callable[..., Any]


def controlPar(control: str) -> str:
    """Name of a control's par on the `Controls` page (`k1` -> `K1`)."""
    return control.capitalize()


def buildPages(params: ParamManager) -> Page:
    """Page `Surface` (first); returns it."""
    page = params.ensurePage("Surface", setToCurrent=False)
    ensure = params.ensureParameter
    for index, (header, (label, _)) in enumerate(SECTIONS.items()):
        ensure(page, header, "Header", label=label, startSection=index > 0)
    _device(page, ensure)
    _map(page, ensure)
    _screen(page, ensure)
    for name, expression in ENABLED.items():
        setIfChanged(requirePar(params.ownerComp, name), "enableExpr", expression)
    sortPage(page, *SETUP_PARS)
    return page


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


def _screen(page: Page, ensure: Ensure) -> None:
    ensure(page, "Map", "Toggle", True, label="Screen Map", help=HELP["Map"])
    ensure(page, "Mapport", "Int", 9981, label="Map Port", min=1024, max=65535, clampMin=True, clampMax=True,
           help=HELP["Mapport"])
    ensure(page, "Openmap", "Pulse", label="Open Map", help=HELP["Openmap"])
    ensure(page, "Maprebuild", "Pulse", label="Rebuild Map", help=HELP["Maprebuild"])
    ensure(page, "Mapremote", "Toggle", False, label="Map From Network", startSection=True, help=HELP["Mapremote"])
    ensure(page, "Mapurl", "String", defaultExpr=MAPURL, readOnly=True, label="Map URL", help=HELP["Mapurl"])
    ensure(page, "Mapqr", "Pulse", label="Map QR Code", help=HELP["Mapqr"])


def section(control: Control) -> tuple[str, int]:
    """Controls with the same section sit together on the `Controls` page: the numbered controls of a kind in one row
    of the grid (`k1`..`k8`), or all the named controls of a kind (`solo`, `play`)."""
    return control.kind, control.row if control.name[-1].isdigit() else 0


def buildControls(params: ParamManager, controls: list[Control]) -> None:
    """One Float par per control on the `Controls` page, in profile order, with a header where the kind changes and a
    separator where the section changes. Pars of other controls are removed."""
    page = params.ensurePage(CONTROLS_PAGE, setToCurrent=False)
    layout = controlLayout(controls)
    for par in list(page.pars):
        if par.name not in layout:
            par.destroy()
    for name, (label, separated) in layout.items():
        if label is None:
            params.ensureParameter(page, name, "Float", 0.0, startSection=separated)
        else:
            params.ensureParameter(page, name, "Header", label=label, startSection=separated)
    sortPage(page, *layout)
    sortPages(params.ownerComp, "Surface", CONTROLS_PAGE)


def controlLayout(controls: list[Control]) -> dict[str, tuple[str | None, bool]]:
    """The pars of the `Controls` page in order. Each with the label of a header (None: the par of a control), and
    whether a separator is drawn above it."""
    layout: dict[str, tuple[str | None, bool]] = {}
    previous: Control | None = None
    for control in controls:
        if previous is None or previous.kind != control.kind:
            layout[f"Kind{len(layout)}"] = (KINDS.get(control.kind, control.kind.capitalize()), previous is not None)
            previous = None
        layout[controlPar(control.name)] = (None, previous is not None and section(previous) != section(control))
        previous = control
    return layout
