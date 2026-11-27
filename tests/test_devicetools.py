"""The tools of a new device (`docs/new-device.md`): `tools/profilecheck.py` with `tools/profilefindings.py`, and
`tools/probelog.py`. Every profile in `profiles/` passes the check."""
from __future__ import annotations

from pathlib import Path

import pytest  # type: ignore[import-not-found]

from midimap.core.profile import FIXED, KINDS, PROFILE_COLUMNS, parseProfile
from tools.probelog import Entry, parseLog, summarise
from tools.probelog import guess as guessed
from tools.profilecheck import findings, report
from tools.profilefindings import (
    ICONS_FILE,
    collisions,
    coverage,
    describe,
    gaps,
    iconNames,
    overlaps,
    unslotted,
)
from tools.profilefindings import cells as covered

from .helpers import MIDIMAP

# A profile `<id>.tsv` and, for the generic driver, its driver table `<id>.driver.tsv`.
DRIVER = ".driver.tsv"
PROFILES = sorted(path for path in (MIDIMAP / "profiles").glob("*.tsv") if not path.name.endswith(DRIVER))
HEAD = list(PROFILE_COLUMNS[:8])


def profile(*lines: list[str]):
    return parseProfile([HEAD, *lines])


def test_describe_names_type_channel_number_and_bytes() -> None:
    assert describe("ch16ctrl13") == "CC 13 ch 16 (BF 0D)"
    assert describe("ch10n37") == "note 37 ch 10 (99 25)"
    assert describe("") == "-"


def test_a_span_covers_its_cells_and_two_controls_on_one_cell_overlap() -> None:
    controls = profile(["s1", "fader", "1", "1", "ch1ctrl1", "1", "1", "3"], ["b1", "button", "3", "1", "ch1ctrl2", "2"])
    assert covered(controls[0]) == [(1, 1), (2, 1), (3, 1)]
    assert overlaps(controls) == ["cell 3,1 taken by ['s1', 'b1']"]


def test_shared_feedback_addresses_are_found_by_status_and_index() -> None:
    controls = profile(["a", "button", "1", "1", "ch1n1", "5"], ["b", "button", "1", "2", "ch1n2", "5"],
                       ["c", "button", "1", "3", "ch2n3", "5"])
    assert collisions(controls) == ["feedback 90 05 shared by ['a', 'b']"]


def test_small_gaps_in_a_run_are_found_and_blocks_are_not() -> None:
    controls = profile(["k[1-2]", "encoder", "1", "[1-2]", "ch1ctrl[1-2]", "-"],
                       ["k[3-4]", "encoder", "1", "[3-4]", "ch1ctrl[4-5]", "-"],
                       ["k[5-6]", "encoder", "1", "[5-6]", "ch1ctrl[20-21]", "-"])
    assert gaps(controls) == ["CC ch 1: [3] missing between 2 and 4"]
    assert unslotted(controls[:1]) == ["k1: no index, so no feedback and no auto-map slot"]


def test_coverage_compares_profile_sources_with_a_probe_log() -> None:
    controls = profile(["k1", "encoder", "1", "1", "ch1ctrl1", "1"], ["k2", "encoder", "1", "2", "ch1ctrl2", "2"])
    messages = [(0xB0, 1, 5), (0x99, 36, 100), (0xE0, 0, 64), (0xF0, 0x7E, 0x00, 0x06, 0x02, 0xF7)]
    assert coverage(controls, messages) == ["ch10n36: in the log, not in the profile",
                                            "ch1ctrl2: in the profile, not in the log (not probed)"]


def test_icon_names_are_read_from_the_panel_icons() -> None:
    names = iconNames(ICONS_FILE.read_text(encoding="utf-8"))
    assert {"chevron-up", "circle", "play", "square"} <= names


def test_shared_addresses_are_errors_only_with_value_feedback(tmp_path: Path) -> None:
    lines = [["a", "button", "1", "1", "ch1n1", "5"], ["b", "button", "1", "2", "ch1n2", "5"]]
    controls = profile(*lines)
    assert findings(controls, None)[0] == []
    driver = tmp_path / "driver.tsv"
    driver.write_text("setting\tvalue\nfeedback\tvalue\n", encoding="utf-8")
    source = tmp_path / "device.tsv"
    source.write_text("\n".join("\t".join(line) for line in [HEAD, *lines]), encoding="utf-8")
    text, code = report(source, driver)
    assert code == 1
    assert "feedback 90 05 shared by ['a', 'b']" in text.split("Errors")[1].split("Warnings")[0]


def test_a_parse_error_is_reported_with_exit_code_1(tmp_path: Path) -> None:
    source = tmp_path / "device.tsv"
    source.write_text("\t".join(HEAD) + "\nk1\tknob\t1\t1\tch1ctrl1\t1\n", encoding="utf-8")
    text, code = report(source, None)
    assert (text, code) == ("Error: profile line 2: kind 'knob' is not one of " + str(KINDS + FIXED), 1)


@pytest.mark.parametrize("path", PROFILES, ids=[path.name for path in PROFILES])
def test_every_profile_passes_the_check(path: Path) -> None:
    driver = path.with_name(path.name.removesuffix(".tsv") + DRIVER)
    text, code = report(path, driver if driver.is_file() else None)
    assert code == 0, text


@pytest.mark.parametrize("kind, values, expected", [
    ("CC", [0, 127, 0], "button (on 127)"),
    ("CC", [0, 1, 64, 127], "absolute 0..127"),
    ("CC", [65, 65, 63], "relative encoder: offset"),
    ("CC", [65, 66], "relative encoder: offset or signed"),
    ("CC", [1, 2, 127, 126], "relative encoder: twos"),
    ("CC", [1, 66], "relative encoder: signed"),
    ("note", [100, 0], "button (note, on velocity [100])"),
    ("pitch bend", [8192], "pitch bend: not a profile source"),
])
def test_guess_reads_kind_and_encoding_from_values(kind: str, values: list[int], expected: str) -> None:
    assert guessed(kind, values) == expected


def test_a_log_is_summarised_per_gesture_and_source() -> None:
    log = ("port\tgesture\tseconds\tbytes\n1\tknob 1\t0.1\tBF 0D 00\n1\tknob 1\t0.2\tBF 0D 7F\n"
           "1\tknob 1\t0.3\tB0 01 41\n1\tknob 1\t0.3\tB0 21 10\n2\tidentity\t1.0\tF0 7E 00 06 02 F7\n"
           "1\tpad\t2.0\t99 24 64\n1\tpad\t2.1\t89 24 00\n1\tbend\t3.0\tE0 00 40\n")
    entries = parseLog(log)
    assert entries[0] == Entry("1", "knob 1", 0.1, (0xBF, 0x0D, 0x00))
    assert summarise(entries).split("\n") == [
        "# knob 1",
        "port 1 CC 13 ch 16  x2  first 0 127  button (on 127)",
        "port 1 CC 1 ch 1  x1  first 65  relative encoder: offset or signed",
        "port 1 CC 33 ch 1  x1  first 16  absolute 16..16",
        "14-bit pair? port 1 CC 1 ch 1 with CC 33", "",
        "# identity", "port 2 sysex F0 7E 00 06 02 F7  x1", "",
        "# pad", "port 1 note 36 ch 10  x2  first 100 0  button (note, on velocity [100])", "",
        "# bend", "port 1 pitch bend ch 1  x1  first 8192  pitch bend: not a profile source",
    ]


@pytest.mark.parametrize("text, message", [
    ("port\tgesture\n", "header"),
    ("port\tgesture\tseconds\tbytes\n1\tknob\t0.1\n", "line 2: 3 cells"),
])
def test_bad_logs_raise(text: str, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        parseLog(text)
