"""The profile check of a new device (`docs/agents/new-device.md`): `tools/profilecheck.py` with
`tools/profilefindings.py`. Every device folder in `devices/` passes the check, with its probe log where one exists. The
probe log tool: `test_probelog.py`."""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest  # type: ignore[import-not-found]

from midimap.core.presets import textCells
from midimap.core.profile import FIXED, KINDS, PROFILE_COLUMNS, parseProfile
from midimap.drivers.settings import parseSettings
from tools.profilecheck import findings, lights, report, rows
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

from .helpers import MIDIMAP, REPO

# A device folder `devices/<id>/`: its profile `profile.tsv` and its driver table `driver.tsv`; its probe log.
DRIVER = "driver.tsv"
PROBES = REPO / "tests" / "probes"
PROFILES = sorted((MIDIMAP / "devices").glob("*/profile.tsv"))
HEAD = list(PROFILE_COLUMNS[:8])


def profile(*lines: list[str]):
    return parseProfile([HEAD, *lines])


def test_rows_name_type_channel_number_bytes_and_encoding() -> None:
    assert describe("ch16ctrl13") == "CC 13 ch 16 (BF 0D)"
    assert describe("ch10n37") == "note 37 ch 10 (99 25)"
    assert describe("ch1pitch") == "pitch bend ch 1 (E0)" and describe("") == "-"
    main = ["main", "encoder", "1", "1", "ch1ctrl28", "28", *["-"] * 7, "offset"]
    controls = parseProfile([list(PROFILE_COLUMNS), main, ["k1", "encoder", "1", "2", "ch1ctrl1", "1"]])
    assert [line[-1] for line in rows(controls)] == ["offset", "-"]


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
                                            "ch1pitch: in the log, not in the profile",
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


def test_the_kinds_a_python_driver_lights_are_left_out_of_the_feedback_warning(tmp_path: Path) -> None:
    controls = profile(["k1", "encoder", "1", "1", "ch1ctrl1", "1"], ["p1", "button", "1", "2", "ch10n36", "36"])
    settings = parseSettings(textCells("setting\tvalue\n"))
    assert findings(controls, settings, ("button",))[1] == [
        "feedback 'none': the index of 1 controls only sets their auto-map slot"]
    assert lights(MIDIMAP / "devices" / "minilab3" / "profile.tsv") == ("button",)
    assert lights(tmp_path / "profile.tsv") == ()


def test_a_parse_error_is_reported_with_exit_code_1(tmp_path: Path) -> None:
    source = tmp_path / "device.tsv"
    source.write_text("\t".join(HEAD) + "\nk1\tknob\t1\t1\tch1ctrl1\t1\n", encoding="utf-8")
    text, code = report(source, None)
    assert (text, code) == ("Error: profile line 2: kind 'knob' is not one of " + str(KINDS + FIXED), 1)


@pytest.mark.parametrize("path", PROFILES, ids=[path.parent.name for path in PROFILES])
def test_every_device_passes_the_check_with_its_driver_table_and_probe_log(path: Path) -> None:
    driver, log = path.with_name(DRIVER), PROBES / f"{path.parent.name}.tsv"
    text, code = report(path, driver if driver.is_file() else None, log if log.is_file() else None)
    assert code == 0, text


def outside(tmp_path: Path) -> Path:
    """A project's device folder outside the repo: the MiniLab 3, with its Python driver, under the id `pads`."""
    shutil.copytree(MIDIMAP / "devices" / "minilab3", tmp_path / "devices" / "pads")
    return tmp_path / "devices"


def test_the_check_runs_on_a_device_folder_outside_the_repo_with_its_python_driver(tmp_path: Path) -> None:
    folder = outside(tmp_path) / "pads"
    text, code = report(folder / "profile.tsv", folder / DRIVER, PROBES / "minilab3.tsv")
    assert code == 0, text
    assert lights(folder / "profile.tsv") == ("button",)
    assert "p[1-8]" not in text.split("Warnings")[1]


# Pyodide (`npm run test:python`) starts no process.
@pytest.mark.skipif(sys.platform == "emscripten", reason="no subprocess in Pyodide")
def test_the_conformance_tests_run_on_a_device_folder_outside_the_repo(tmp_path: Path) -> None:
    command = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_conformance.py",
               "--devices", str(outside(tmp_path))]
    done = subprocess.run(command, cwd=REPO, capture_output=True, text=True, check=False)
    assert done.returncode == 0 and "4 passed" in done.stdout, done.stdout + done.stderr
