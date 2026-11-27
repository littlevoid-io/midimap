"""Page `Controls` of midimap. Run from the repo root: `python -m pytest modules/midimap/tests`."""
from __future__ import annotations

from types import SimpleNamespace
from typing import Any, cast

import pytest  # type: ignore[import-not-found]

import __main__
from midimap.core.profile import Control
from midimap.td.comp.controls import (
    Listed,
    bindControls,
    bindExpression,
    controlLayout,
    laidOut,
)

from .helpers import binding
from .stand_ins import ParMode, Value


class ControlPar(Value):
    """A par of the `Controls` page: value, mode, bind expression, label and range."""

    def __init__(self):
        super().__init__(0.0)
        self.bindExpr, self.label, self.normMin, self.normMax = "", "", 0.0, 1.0


def test_control_pars_get_a_header_per_kind_and_a_separator_per_section() -> None:
    controls = [Control("k1", "encoder", 1, 3, "", 1), Control("k2", "encoder", 1, 4, "", 2),
                Control("k9", "encoder", 2, 3, "", 3), Control("b1", "button", 8, 3, "", 4),
                Control("solo", "button", 8, 1, "", 5), Control("play", "button", 5, 1, "", 6)]
    assert controlLayout(controls) == {
        "Encodershead": ("Encoders", False), "K1": (None, False), "K2": (None, False), "K9": (None, True),
        "Buttonshead": ("Buttons", True), "B1": (None, False), "Solo": (None, True), "Play": (None, False)}


def test_a_kind_that_comes_back_gets_a_header_of_its_own() -> None:
    controls = [Control("k1", "encoder", 1, 3, "", 1), Control("b1", "button", 8, 3, "", 2),
                Control("k2", "encoder", 1, 4, "", 3)]
    assert list(controlLayout(controls)) == ["Encodershead", "K1", "Buttonshead", "B1", "Encodershead4", "K2"]


def test_a_page_laid_out_already_is_not_built_again() -> None:
    layout = controlLayout([Control("k1", "encoder", 1, 3, "", 1), Control("k9", "encoder", 2, 3, "", 2)])
    listed: Listed = [("Encodershead", "Encoders", False), ("K1", None, False), ("K9", None, True)]
    assert laidOut(listed, layout)
    assert not laidOut([listed[0], listed[2], listed[1]], layout)
    assert not laidOut([("Encodershead", "Faders", False), *listed[1:]], layout)
    assert not laidOut([*listed[:2], ("K9", None, False)], layout)
    assert not laidOut(listed[:2], layout)


def test_an_unbound_control_par_keeps_no_bind_expression(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(__main__, "ParMode", ParMode, raising=False)
    par = ControlPar()
    comp = cast("Any", SimpleNamespace(path="/midimap", par={"K1": par}))
    owner = SimpleNamespace(id=7, path="/project/noise1")
    target = cast("Any", SimpleNamespace(owner=owner, name="Seed", isPulse=False))
    controls = [Control("k1", "encoder", 1, 3, "", 1)]
    bindControls(comp, controls, [binding("k1", "noise1:Seed")], {"noise1:Seed": target})
    assert (par.mode, "op(7).par.Seed" in par.bindExpr) == (ParMode.BIND, True)
    bindControls(comp, controls, [], {})
    assert (par.mode, par.bindExpr, par.val, par.label) == (ParMode.CONSTANT, "", 0.0, "k1")


def test_a_bind_expression_finds_its_owner_by_id_at_its_path() -> None:
    geo = SimpleNamespace(path="/project/geo1", par=SimpleNamespace(Tx=object()))
    expression = bindExpression(7, "/project/geo1", "Tx")
    lookup = {7: geo}.get
    assert eval(expression, {"op": lookup}) is geo.par.Tx
    geo.path = "/project/geo2"
    assert eval(expression, {"op": lookup}) is None
    assert eval(expression, {"op": {}.get}) is None
