"""The write loop of `Host.apply` on the target pars of TouchDesigner (`comp/targets.py`), on stand-ins for the TD
pars: page drives reach the pars, a par in another mode is skipped."""
from __future__ import annotations

from types import SimpleNamespace
from typing import cast

import pytest  # type: ignore[import-not-found]

import __main__
from midimap.core.events import Input
from midimap.core.params import ACTION
from midimap.core.session import Session
from midimap.core.writes import applied
from midimap.td.comp.targets import ParTargets, read

from .helpers import binding, lcxl3


class Parameter:
    """A float or toggle par; `mode` as `ParMode` names it."""

    valid = True
    isMenu = isPulse = isMomentary = isInt = False

    def __init__(self, val: float, mode: str = "CONSTANT", isToggle: bool = False):
        self.val, self.mode, self.isToggle = val, mode, isToggle

    def eval(self) -> float:
        return self.val


def test_page_drives_reach_the_target_pars(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(__main__, "ParMode", SimpleNamespace(CONSTANT="CONSTANT", BIND="BIND"), raising=False)
    pars = {"a:X": Parameter(0.0), "a:On": Parameter(0.0, isToggle=True), "a:E": Parameter(0.0, "EXPRESSION")}
    targets = cast("dict[str, Par]", pars)
    session = Session(lcxl3())
    session.bind([binding("s1"), binding("b1", "a:On", "toggle", stepped=True), binding("k1", "a:E"),
                  binding("pagedown", "page.next", ACTION), binding("trackright", "layer.next", ACTION)])
    actions: list[str] = []
    for control, value in (("s1", 0.7), ("b1", 1.0), ("b1", 0.0), ("k1", 0.4), ("pagedown", 1.0), ("trackright", 1.0)):
        skipped = applied(session.drive(Input(control, value), lambda target: read(targets[target])), dict(targets),
                          ParTargets(cast("COMP", None)), actions.append)
        assert skipped == (["a:E"] if control == "k1" else [])
    assert (pars["a:X"].val, pars["a:On"].val, pars["a:E"].val) == (pytest.approx(0.7), True, 0.0)
    assert actions == ["page.next", "layer.next"]
