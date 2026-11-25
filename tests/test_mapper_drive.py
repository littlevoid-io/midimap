"""Mapper page input (`Session.drive`): device positions stay, encoders follow, and the writes reach the target pars
through the write loop of `MapperExt.Apply`, on stand-ins for the TD pars."""
from __future__ import annotations

from types import SimpleNamespace
from typing import cast

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.comp.targets import ParTargets, read
from littlelib.midi.mapper.comp.writes import applied
from littlelib.midi.mapper.core.events import Input
from littlelib.midi.mapper.core.params import ACTION
from littlelib.midi.mapper.core.session import Session
from mapper_helpers import Host, binding, lcxl3

import __main__


class Parameter:
    """A float or toggle par; `mode` as `ParMode` names it."""

    valid = True
    isMenu = isPulse = isMomentary = isInt = False

    def __init__(self, val: float, mode: str = "CONSTANT", isToggle: bool = False):
        self.val, self.mode, self.isToggle = val, mode, isToggle

    def eval(self) -> float:
        return self.val


def test_a_drive_moves_no_device_position_and_a_far_fader_waits() -> None:
    host = Host([binding("s1")], X=0.5)
    host.send("s1", 0.5)
    assert host.drive("s1", 0.8) == [("a:X", pytest.approx(0.8))]
    assert (host.state("s1").physical, host.state("s1").pickup) == (0.5, True)


def test_a_fader_the_device_never_sent_does_not_wait_after_a_drive() -> None:
    host = Host([binding("s1")], X=0.5)
    host.drive("s1", 0.7)
    assert (host.state("s1").physical, host.state("s1").pickup) == (None, False)


def test_an_encoder_gets_its_driven_position_on_the_next_sync() -> None:
    host = Host([binding()], X=0.0)
    host.send("k1", 0.1)
    host.drive("k1", 0.5)
    states = host.session.states(host.read)
    assert host.session.syncs(states) == [("k1", pytest.approx(0.5))]
    assert host.session.syncs(states) == []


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
