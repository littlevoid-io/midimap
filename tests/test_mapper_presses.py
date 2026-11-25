"""Presses held across a layer change or a page turn (`docs/layers.md#held-buttons`): a release acts on the bindings
its press reached."""
from __future__ import annotations

import pytest
from littlelib.midi.mapper.core.actions import SHIFTED
from littlelib.midi.mapper.core.events import Write
from littlelib.midi.mapper.core.params import Binding
from littlelib.midi.mapper.core.registry import Registry
from littlelib.midi.mapper.core.writes import applied
from mapper_helpers import Host, binding

FIRE = binding("b1", "a:Fire", "pulse", stepped=True)
OTHER = binding("b1", "a:Other", "pulse", stepped=True)


@pytest.mark.parametrize("rebinds", [
    [[OTHER._replace(layer=2)]],
    [[OTHER._replace(layer=SHIFTED)]],
    [[OTHER]],
    [[OTHER], [OTHER._replace(layer=2)]],
    [[FIRE]],
    [[]],
], ids=["layer change", "shift binding", "page turn", "page turn and layer change", "falls through", "target removed"])
def test_a_momentary_press_is_released_on_the_binding_it_was_pressed_on(rebinds: list[list[Binding]]) -> None:
    host = Host([FIRE], Fire=0.0, Other=0.0)
    assert host.send("b1", 1.0) == [Write("a:Fire", 1.0)]
    for bindings in rebinds:
        host.session.bind(bindings)
    assert (host.send("b1", 0.0), host.values["a:Other"]) == ([Write("a:Fire", 0.0)], 0.0)


def test_the_release_of_a_target_removed_from_the_map_is_skipped() -> None:
    """The session still releases the removed target; the mapper has no par for it and skips the write."""
    assert applied([Write("a:Fire", 0.0)], {}, Registry(), lambda name: None) == ["a:Fire"]


def test_the_new_binding_acts_from_its_first_press() -> None:
    host = Host([FIRE], Fire=0.0, Other=0.0)
    host.drive("b1", 1.0)
    host.session.bind([OTHER])
    host.drive("b1", 0.0)
    assert host.drive("b1", 1.0) == [Write("a:Other", 1.0)]


def test_a_release_without_a_press_writes_nothing() -> None:
    assert Host([FIRE], Fire=1.0).send("b1", 0.0) == []


def test_a_toggle_acts_on_its_press_only() -> None:
    toggle = binding("b2", "a:On", "toggle", stepped=True)
    host = Host([toggle], On=0.0, Off=0.0)
    assert host.send("b2", 1.0) == [Write("a:On", 1.0)]
    host.session.bind([toggle._replace(target="a:Off", layer=2)])
    assert (host.send("b2", 0.0), host.values) == ([], {"a:On": 1.0, "a:Off": 0.0})


def test_the_session_names_the_targets_of_held_buttons() -> None:
    host = Host([FIRE], Fire=0.0, Other=0.0)
    host.send("b1", 1.0)
    host.session.bind([])
    assert host.session.down() == {"a:Fire"}
    host.send("b1", 0.0)
    assert host.session.down() == set()
