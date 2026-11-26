"""Custom pages of the mapper, built on a stand-in of `ParamManager`. Run from the folder holding `littlelib`:
`python -m pytest littlelib/tests`."""
from __future__ import annotations

from typing import Any, cast

from littlelib.midi.mapper.comp.help import HELP
from littlelib.midi.mapper.comp.pagepars import DEVICE_PARS, MAP_PARS
from littlelib.midi.mapper.comp.panelpars import (
    ACCESS_PARS,
    PANEL_ENABLED,
    PANEL_PARS,
    START_PARS,
    buildPanel,
)
from littlelib.midi.mapper.comp.pars import (
    ACTIONS_HEADER,
    PAGES,
    PORTS,
    SETUP_PARS,
    USED,
    buildPages,
)
from littlelib.midi.mapper.core.actions import ACTION_PARS
from stand_ins import Value


class Page:
    """A custom page: the pars made on it in order, sorted in the order `sort` named."""

    def __init__(self, name: str):
        self.name = name
        self.parTuplets: list[Any] = []
        self.made: list[str] = []
        self.sorted: tuple[str, ...] = ()

    def sort(self, *names: str) -> None:
        self.sorted = names


class Made(Value):
    """A par made by `ensureParameter`: a value, a default and an enable expression."""

    default = ""
    enableExpr = ""


class Comp:
    """The `mapper` COMP: its pages in the order `sortCustomPages` named, and a par per name with its `enableExpr`."""

    def __init__(self, pages: dict[str, Page]):
        self.pages = pages
        self.order: tuple[str, ...] = ()
        self.par: dict[str, Made] = {}

    @property
    def customPages(self) -> list[Page]:
        return list(self.pages.values())

    def sortCustomPages(self, *names: str) -> None:
        self.order = names


class Params:
    """`ParamManager`: the pages and pars made, in order, with their type and attributes; the key exists already."""

    def __init__(self):
        self.pages: dict[str, Page] = {}
        self.ownerComp = Comp(self.pages)
        self.made: dict[str, tuple[str, dict[str, Any]]] = {}

    def ensurePage(self, name: str, setToCurrent: bool) -> Page:
        return self.pages.setdefault(name, Page(name))

    def ensureParameter(self, page: Page, name: str, type: str, default: Any = None, **kwargs: Any) -> Made:
        self.made[name] = (type, kwargs)
        page.made.append(name)
        self.ownerComp.par[name] = Made("key")
        return self.ownerComp.par[name]


def builtPanel() -> Params:
    params = Params()
    buildPanel(cast("Any", params))
    return params


def builtPages() -> Params:
    """The pages built on a COMP that has `Controls` and `Actions` already, in an order to sort."""
    params = Params()
    params.ensurePage("Controls", setToCurrent=False)
    params.ensurePage("Actions", setToCurrent=False)
    buildPages(cast("Any", params))
    return params


def test_the_panel_page_has_no_header_of_its_own() -> None:
    params = builtPanel()
    assert "Panelhead" not in params.made
    assert next(iter(params.made)) == "Panelmode"


def test_access_section_under_its_header_then_the_rebuild_under_a_separator() -> None:
    params = builtPanel()
    assert params.made["Accesshead"] == ("Header", {"label": "Access", "startSection": True})
    assert PANEL_PARS[-len(ACCESS_PARS) - 2:] == ("Accesshead", *ACCESS_PARS, "Rebuildpanel")
    assert params.made["Panelkeyrequired"][1]["startSection"] is False
    assert list(params.made) == list(PANEL_PARS)
    assert params.pages["Panel"].sorted == PANEL_PARS
    assert params.made["Rebuildpanel"][1] | {"help": ""} == {"label": "Rebuild Panel", "startSection": True, "help": ""}


def test_the_window_place_follows_the_port_under_a_separator_and_greys_out_with_the_panel() -> None:
    params = builtPanel()
    place = ("Panelwidth", "Panelheight", "Panelx", "Panely")
    assert PANEL_PARS[PANEL_PARS.index("Panelport") + 1:][:4] == place
    assert {name: params.made[name][1]["label"] for name in place[2:]} == {"Panelx": "X", "Panely": "Y"}
    width, height = params.made["Panelwidth"][1], params.made["Panelheight"][1]
    assert (width["label"], width["startSection"], width["min"], width["clampMin"]) == ("Width", True, 200, True)
    assert (height["label"], height.get("startSection"), height["min"]) == ("Height", None, 200)
    assert {PANEL_ENABLED[name] for name in place} == {"me.par.Panelactive"}


def test_the_start_page_holds_the_primary_setup_in_sections() -> None:
    params = builtPages()
    assert SETUP_PARS == ("Devicehead", "Active", "Driver", "Inport", "Outport", "Reload", "Status", "Inportused",
                          "Outportused",
                          "Maphead", "Mapfile", "Presetshead", "Presetfolder",
                          "Followhead", "Followselection", "Followedoperator",
                          "Panelhead", *START_PARS)
    assert START_PARS == ("Panelactive", "Panelopen", "Panelshowqrcode")
    assert sorted(params.pages["Mapper"].made) == sorted(SETUP_PARS)
    assert params.pages["Mapper"].sorted == SETUP_PARS
    assert params.made["Panelhead"] == ("Header", {"label": "Panel", "startSection": True})
    labels = {name: params.made[name][1]["label"] for name in START_PARS}
    assert labels == {"Panelactive": "Panel Active", "Panelopen": "Open Panel", "Panelshowqrcode": "Show Panel QR Code"}
    assert {name: params.made[name][0] for name in PORTS} == dict.fromkeys(PORTS, "String[]")
    assert all(params.made[name][1]["menuSource"] == source for name, source in PORTS.items())
    assert {name: params.made[name][1]["readOnly"] for name in USED} == dict.fromkeys(USED, True)


def test_the_pages_come_in_order_and_each_par_sits_on_one_page() -> None:
    params = builtPages()
    assert PAGES == ("Mapper", "Panel", "Map", "Device", "Actions", "Controls")
    assert params.ownerComp.order == PAGES
    assert params.pages["Map"].sorted == MAP_PARS
    assert params.pages["Device"].sorted == DEVICE_PARS
    assert params.pages["Actions"].sorted == (ACTIONS_HEADER, *ACTION_PARS)
    made = [name for page in params.pages.values() for name in page.made]
    assert len(made) == len(set(made))


def test_map_page_separates_the_preset_and_the_offer() -> None:
    params = builtPages()
    separated = [name for name in MAP_PARS if params.made[name][1].get("startSection")]
    assert separated == ["Preset", "Builtinpars"]
    assert params.made["Followclosegaps"][1]["label"] == "Follow Close Gaps"


def test_every_par_has_help_and_the_qr_code_keeps_its_enable_expression() -> None:
    params = builtPages()
    assert all(attributes["help"] == HELP[name] for name, (kind, attributes) in params.made.items()
               if kind != "Header" or name == ACTIONS_HEADER)
    assert params.ownerComp.par["Panelshowqrcode"].enableExpr == "me.par.Panelactive and me.par.Panelnetworkaccess"
