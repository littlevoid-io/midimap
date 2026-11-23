"""Page `Panel` of the mapper, built on a stand-in of `ParamManager`. Run from the folder holding `littlelib`:
`python -m pytest littlelib/tests`."""
from __future__ import annotations

from typing import Any, cast

from littlelib.midi.mapper.comp.help import HELP
from littlelib.midi.mapper.comp.panelpars import ACCESS_PARS, PANEL_PARS, buildPanel
from stand_ins import Value


class Page:
    """A custom page: its pars sorted in the order `sort` named."""

    def __init__(self):
        self.parTuplets: list[Any] = []
        self.sorted: tuple[str, ...] = ()

    def sort(self, *names: str) -> None:
        self.sorted = names


class Params:
    """`ParamManager`: the pars made, in order, with their type and attributes; the key exists already."""

    def __init__(self):
        self.page = Page()
        self.made: dict[str, tuple[str, dict[str, Any]]] = {}

    def ensurePage(self, name: str, setToCurrent: bool) -> Page:
        return self.page

    def ensureParameter(self, page: Page, name: str, type: str, default: Any = None, **kwargs: Any) -> Value:
        self.made[name] = (type, kwargs)
        return Value("key")


def built() -> Params:
    params = Params()
    buildPanel(cast("Any", params))
    return params


def test_the_panel_page_has_no_header_of_its_own() -> None:
    params = built()
    assert "Panelhead" not in params.made
    assert next(iter(params.made)) == "Panelactive"


def test_key_and_network_pars_sit_in_the_section_access_under_its_header() -> None:
    params = built()
    assert params.made["Accesshead"] == ("Header", {"label": "Access", "startSection": True})
    assert PANEL_PARS[-len(ACCESS_PARS) - 1:] == ("Accesshead", *ACCESS_PARS)
    assert params.made["Panelkeyrequired"][1]["startSection"] is False
    assert list(params.made) == list(PANEL_PARS)
    assert params.page.sorted == PANEL_PARS


def test_every_par_of_the_page_but_the_header_has_help() -> None:
    params = built()
    assert all(attributes["help"] == HELP[name] for name, (kind, attributes) in params.made.items() if kind != "Header")
