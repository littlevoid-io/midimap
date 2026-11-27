"""The capture of target values on the ports in memory (`core/captures.py`, `preset_world.py`): which pars a preset
holds, also outside the map, and the stored texts it keeps."""
from __future__ import annotations

from littlelib.midi.mapper.core.captures import capture
from littlelib.midi.mapper.core.params import Param
from littlelib.midi.mapper.core.rows import Row

from .preset_world import World


def test_a_capture_holds_found_writable_values_of_a_held_style_once_in_order() -> None:
    world = World([Row("k1", "noise1:Amp"), Row("k2", "noise1:Seed")])
    lfo = world.registry.add("lfo1", {"Rate": 2.0, "Go": 0.0, "Text": 0.0})
    lfo.pars["Go"].shape = Param("", "", "pulse")
    lfo.pars["Text"].shape = None
    world.noise.pars["Seed"].driven = True
    targets = ["lfo1:Rate", "noise1:Amp", "noise1:Seed", "lfo1:Go", "lfo1:Text", "gone1:X", "lfo1:Rate"]
    assert capture(world.map, targets, {}) == {"lfo1:Rate": "2", "noise1:Amp": "0.5"}


def test_a_capture_keeps_a_stored_text_that_reads_as_the_current_value() -> None:
    world = World([Row("k1", "noise1:Amp"), Row("k2", "geo1:Tx")])
    world.geo.pars["Tx"].value = 0.25
    stored = {"noise1:Amp": "0.50", "geo1:Tx": "0.2"}
    assert capture(world.map, ["noise1:Amp", "geo1:Tx"], stored) == {"noise1:Amp": "0.50", "geo1:Tx": "0.25"}


def test_a_capture_skips_a_target_whose_owner_is_gone() -> None:
    world = World([Row("k1", "noise1:Amp")])
    world.registry.owners.remove(world.noise)
    assert capture(world.map, ["noise1:Amp"], {}) == {}
