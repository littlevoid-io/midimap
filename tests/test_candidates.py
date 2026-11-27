"""The port pairs that may be the device (`core/candidates.py`), by the naming of the XL3 and of the MiniLab 3 (their
driver tables): candidates by the token, excluded ports, the order of roles and units, names without a unit."""
from __future__ import annotations

from midimap.core.candidates import pairs
from midimap.devices.catalog import SUPPORTS
from midimap.drivers.support import Naming

# The MIDI ports TouchDesigner sees on Windows with one XL3 plugged in (2026-11-26).
INPUTS = ["loopMIDI Port", "LCXL3 1 MIDI", "MIDIIN2 (LCXL3 1 MIDI)"]
OUTPUTS = ["Microsoft GS Wavetable Synth", "loopMIDI Port", "LCXL3 1 MIDI", "MIDIOUT2 (LCXL3 1 MIDI)",
           "MIDIOUT3 (LCXL3 1 MIDI)", "MIDIOUT4 (LCXL3 1 MIDI)"]
DAW = ("MIDIIN2 (LCXL3 1 MIDI)", "MIDIOUT2 (LCXL3 1 MIDI)")
PLAIN = ("LCXL3 1 MIDI", "LCXL3 1 MIDI")
# The naming of the XL3 ports, from its driver table.
NAMING = SUPPORTS["lcxl3"].naming
assert NAMING is not None
# The pairs of these ports in the order they are tried.
WINDOWS = [DAW, PLAIN, ("MIDIIN2 (LCXL3 1 MIDI)", "LCXL3 1 MIDI"), ("LCXL3 1 MIDI", "MIDIOUT2 (LCXL3 1 MIDI)")]


def test_the_windows_ports_pair_the_daw_port_first_then_the_plain_port_then_the_mixed_pairs() -> None:
    assert pairs(NAMING, INPUTS, OUTPUTS) == WINDOWS


def test_ports_of_other_devices_and_excluded_ports_are_no_candidates() -> None:
    found = {port for pair in pairs(NAMING, INPUTS, OUTPUTS) for port in pair}
    assert found == {"LCXL3 1 MIDI", "MIDIIN2 (LCXL3 1 MIDI)", "MIDIOUT2 (LCXL3 1 MIDI)"}


def test_the_daw_hint_ranks_after_the_windows_port_and_before_the_plain_port() -> None:
    inputs, outputs = ["LCXL3 1 MIDI In", "LCXL3 1 DAW In"], ["LCXL3 1 MIDI Out", "LCXL3 1 DAW Out"]
    assert pairs(NAMING, inputs, outputs)[:2] == [("LCXL3 1 DAW In", "LCXL3 1 DAW Out"),
                                                   ("LCXL3 1 MIDI In", "LCXL3 1 MIDI Out")]


def test_a_second_unit_is_its_own_group_after_the_first() -> None:
    inputs, outputs = ([name.replace("LCXL3 1", "LCXL3 2") for name in names] for names in (INPUTS, OUTPUTS))
    found = pairs(NAMING, inputs + INPUTS, outputs + OUTPUTS)
    assert found[:4] == WINDOWS
    assert found[4] == ("MIDIIN2 (LCXL3 2 MIDI)", "MIDIOUT2 (LCXL3 2 MIDI)") and len(found) == 8
    assert all(("LCXL3 1" in pair[0]) == ("LCXL3 1" in pair[1]) for pair in found)


def test_a_token_matches_whole_unit_numbers_only() -> None:
    assert pairs(NAMING, ["LCXL3 12 MIDI", "LCXL31 MIDI"], ["LCXL3 12 MIDI", "LCXL3 1"]) == [
        ("LCXL3 12 MIDI", "LCXL3 12 MIDI")]


# The ports of one MiniLab 3 on Windows (probe 2026-11-27), no unit number, among ports of other devices.
MINILAB_INPUTS = ["loopMIDI Port", "Minilab3", "MIDIIN2 (Minilab3)", "MIDIIN3 (Minilab3)", "MIDIIN4 (Minilab3)"]
MINILAB_OUTPUTS = ["Microsoft GS Wavetable Synth", "Minilab3", "MIDIOUT2 (Minilab3)", "MIDIOUT3 (Minilab3)",
                   "MIDIOUT4 (Minilab3)"]
MINILAB = ("Minilab3", "Minilab3")


def test_names_without_a_unit_number_are_one_unit_and_the_minilab_keeps_only_its_plain_pair() -> None:
    naming = SUPPORTS["minilab3"].naming
    assert naming is not None
    assert pairs(naming, MINILAB_INPUTS, MINILAB_OUTPUTS) == [MINILAB]
    assert pairs(Naming("Minilab3"), ["Minilab31", "MIDIIN2 (Minilab3)"], ["Minilab3"]) == [
        ("MIDIIN2 (Minilab3)", "Minilab3")]
