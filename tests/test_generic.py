"""Generic driver set up by a driver table (its port naming too), profile sources, and the map file path."""
from __future__ import annotations

import os

import pytest  # type: ignore[import-not-found]

from midimap.core.events import Input, State
from midimap.core.paths import collapsed
from midimap.core.profile import PROFILE_COLUMNS, parseProfile, sourceStatus
from midimap.drivers.driver import Driver, bySource
from midimap.drivers.midi import Report, ticks
from midimap.drivers.settings import Settings, parseSettings
from midimap.drivers.support import Naming, Support

PROFILE = parseProfile([["control", "kind", "row", "col", "source", "index"],
                        ["k1", "encoder", "1", "1", "ch2ctrl10", "10"], ["s1", "fader", "2", "1", "ch1ctrl3", "-"],
                        ["b1", "button", "3", "1", "ch10n37", "37"]])
SOURCES = bySource(PROFILE)
TABLE = [["setting", "value"], ["name", "Twister"], ["start", "B0 7F 01"], ["start", "F0 7E 7F 06 01 F7"],
         ["ready", "F0 7E 00 06 02"], ["stop", "B0 7F 00"], ["encoder", "twos"], ["feedback", "value"]]


def test_a_driver_table_sets_every_setting() -> None:
    assert parseSettings(TABLE) == Settings("Twister", ((0xB0, 0x7F, 1), (0xF0, 0x7E, 0x7F, 0x06, 0x01, 0xF7)),
                                            ((0xB0, 0x7F, 0),), (0xF0, 0x7E, 0x00, 0x06, 0x02), "twos", "value")


def test_port_settings_name_the_ports_and_the_driver_finds_them_by_it() -> None:
    lines = [["port", "TWISTER"], ["role", "MIDIIN2 MIDIOUT2"], ["role", "DAW DAW"], ["exclude", "DIN"]]
    settings = parseSettings([["setting", "value"], *lines])
    naming = Naming("TWISTER", (("MIDIIN2", "MIDIOUT2"), ("DAW", "DAW")), ("DIN",))
    assert settings == Settings(naming=naming)
    assert Driver(settings).SUPPORT == Support("MIDI controller", naming=naming)
    assert Driver(Settings(), "Generic").SUPPORT == Support("Generic")


def test_missing_and_default_settings_keep_their_defaults() -> None:
    assert parseSettings([["setting", "value"]]) == Settings()
    assert parseSettings([["setting", "value"], ["encoder", "-"], ["name"]]) == Settings()


@pytest.mark.parametrize(("lines", "error"), [
    ([["colour", "red"]], "driver line 2: setting 'colour'"),
    ([["name", "a"], ["name", "b"]], "settings given twice ['name']"),
    ([["encoder", "relative"]], "driver line 2: encoder 'relative'"),
    ([["feedback", "rgb"]], "driver line 2: feedback 'rgb'"),
    ([["start", "B0 7F 1"]], "driver line 2: message 'B0 7F 1'"),
    ([["start", "7F 01"]], "message '7F 01'"),
    ([["start", "B0 80 01"]], "message 'B0 80 01'"),
    ([["start", "F0 7E 7F"]], "message 'F0 7E 7F'"),
    ([["start", "zz"]], "message 'zz'"),
    ([["port", "A"], ["port", "B"]], "settings given twice ['port']"),
    ([["port", "A"], ["role", "MIDIIN2"]], "driver line 3: role 'MIDIIN2' is not the text of the in and of the out"),
    ([["role", "DAW DAW"]], "role and exclude need a port"),
    ([["exclude", "DIN"]], "role and exclude need a port"),
])
def test_an_invalid_driver_table_raises(lines: list[list[str]], error: str) -> None:
    with pytest.raises(ValueError, match=error.replace("[", r"\[").replace("]", r"\]")):
        parseSettings([["setting", "value"], *lines])


def test_a_wrong_header_raises() -> None:
    with pytest.raises(ValueError, match="driver: header"):
        parseSettings([["key", "value"]])


def test_relative_encoders_send_ticks_in_their_mode() -> None:
    assert [ticks(value, "offset") for value in (65, 63, 64)] == [1, -1, 0]
    assert [ticks(value, "twos") for value in (1, 127, 120)] == [1, -1, -8]
    assert [ticks(value, "signed") for value in (1, 65, 72)] == [1, -1, -8]


def test_the_generic_driver_decodes_by_its_settings() -> None:
    driver = Driver(parseSettings(TABLE))
    assert (driver.NAME, driver.HANDSHAKE) == ("Twister", True)
    assert driver.decode(SOURCES, (0xF0, 0x7E, 0x00, 0x06, 0x02, 0x00, 0x20, 0xF7)) == Report("ready", 1)
    assert driver.decode(SOURCES, (0xB1, 10, 127)) == Input("k1", -1.0, relative=True)
    assert driver.decode(SOURCES, (0xB0, 3, 127)) == Input("s1", 1.0)
    assert driver.decode(SOURCES, (0x99, 37, 100)) == Input("b1", 1.0)
    assert driver.start(PROFILE) == [(0xB0, 0x7F, 1), (0xF0, 0x7E, 0x7F, 0x06, 0x01, 0xF7)]
    assert driver.stop() == [(0xB0, 0x7F, 0)]
    assert Driver(Settings()).HANDSHAKE is False


def test_an_encoding_of_the_profile_wins_over_the_encoder_of_the_settings() -> None:
    sources = bySource(parseProfile([list(PROFILE_COLUMNS), ["k1", "encoder", "1", "1", "ch1ctrl1", "1"],
                                     ["k2", "encoder", "1", "2", "ch1ctrl2", "2", *["-"] * 7, "offset"]]))
    for encoder in ("absolute", "twos"):
        driver = Driver(Settings(encoder=encoder))
        assert driver.decode(sources, (0xB0, 2, 62)) == Input("k2", -2.0, relative=True)
    assert Driver(Settings()).decode(sources, (0xB0, 1, 127)) == Input("k1", 1.0)
    assert Driver(Settings(encoder="twos")).decode(sources, (0xB0, 1, 127)) == Input("k1", -1.0, relative=True)


def test_value_feedback_echoes_changed_levels_to_controls_with_an_index() -> None:
    driver = Driver(Settings(feedback="value"))
    states = [State("k1", "X", "", 0.5, "ffffff", ""), State("s1", "Y", "", 1.0, "ffffff", ""),
              State("b1", "", "", None, None, "")]
    assert driver.feedback(PROFILE, {}, states, {}) == [(0xB1, 10, 64), (0x99, 37, 0)]
    previous = {state.control: state for state in states}
    action = State("b1", "Next page", "", None, "ffffff", "")
    assert driver.feedback(PROFILE, previous, [states[0], action], {}) == [(0x99, 37, 127)]
    assert driver.position(PROFILE[0], 0.5) == []


def test_source_status_is_the_status_byte_of_a_channel_name() -> None:
    assert (sourceStatus("ch16ctrl13"), sourceStatus("ch10n37"), sourceStatus("ch2pitch")) == (0xBF, 0x99, 0xE1)
    with pytest.raises(ValueError, match="channel name"):
        sourceStatus("pitch")


def test_a_profile_source_has_a_channel_from_1_to_16_and_a_number_to_127() -> None:
    for source in ("ch17ctrl1", "ch0ctrl1", "ch1ctrl128", "ch1ctrl", "ch1pitch3"):
        with pytest.raises(ValueError, match="channel 1-16"):
            parseProfile([["control", "kind", "row", "col", "source", "index"], ["k1", "encoder", "1", "1", source, "1"]])


def test_a_pitch_bend_source_reads_its_14_bits_and_value_feedback_sends_it_nothing() -> None:
    strip = parseProfile([["control", "kind", "row", "col", "source", "index"], ["pitch", "fader", "1", "1", "ch1pitch",
                                                                                   "1"]])
    driver = Driver(Settings(feedback="value"))
    assert driver.decode(bySource(strip), (0xE0, 0x7F, 0x7F)) == Input("pitch", 1.0)
    assert driver.decode(bySource(strip), (0xE0, 0x00, 0x40)) == Input("pitch", 8192 / 16383)
    assert driver.feedback(strip, {}, [State("pitch", "Amp", "", 0.5, "ffffff", "")], {}) == []


def test_a_path_inside_the_folder_is_stored_relative_to_it(tmp_path) -> None:
    folder = str(tmp_path / "project")
    assert collapsed(os.path.join(folder, "maps", "map.tsv"), folder) == "maps/map.tsv"
    assert collapsed(os.path.join(folder, "maps", "..", "map.tsv"), folder) == "map.tsv"
    outside = str(tmp_path / "other" / "map.tsv")
    assert collapsed(outside, folder) == outside
    assert collapsed(str(tmp_path / "project2" / "map.tsv"), folder) == str(tmp_path / "project2" / "map.tsv")
    assert collapsed(os.path.join(folder, "..", "x.tsv"), folder) == os.path.join(folder, "..", "x.tsv")
    assert collapsed("maps/map.tsv", folder) == "maps/map.tsv"
    assert collapsed("", folder) == ""
