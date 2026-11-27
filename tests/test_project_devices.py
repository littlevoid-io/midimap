"""The device folders of a project (`Devicefolder`, `devices/catalog.py` `merged`, `devices/loader.py`): beside the
built-in devices, one of a built-in id replaces it, a broken one is left out with its error; and the automatic driver
(`Catalog.choose`) by the port names. The import of a project driver from the zip of `midimap.tox`: `test_export.py`."""
from __future__ import annotations

import shutil
from pathlib import Path

import pytest  # type: ignore[import-not-found]

from midimap.devices.catalog import AUTOMATIC, BUILTIN, DEVICES, FOLDER, GENERIC, merged
from midimap.devices.loader import load, renamed
from midimap.drivers.driver import Driver

PROFILE = "control\tkind\trow\tcol\tsource\tindex\nk1\tencoder\t1\t1\tch1ctrl1\t1\n"
DESK = {"profile.tsv": PROFILE, "driver.tsv": "setting\tvalue\nname\tDesk\nport\tDESK\n"}
# A driver module as a project writes it: it imports `midimap` (`_midimap` in `midimap.tox`).
LIGHTS = "from midimap.drivers.driver import Driver\n\n\nclass Desk(Driver):\n    FLOORS = {'fader': 0.3}\n"
XL3 = ["LCXL3 1 MIDIIN2", "LCXL3 1"], ["LCXL3 1 MIDIOUT2", "LCXL3 1"]
MINILAB = ["Minilab3", "MIDIIN2 (Minilab3)", "MIDIIN3 (Minilab3)"], ["Minilab3", "MIDIOUT2 (Minilab3)"]


def device(root: Path, name: str, files: dict[str, str]) -> Path:
    (root / name).mkdir(parents=True)
    for file, text in files.items():
        (root / name / file).write_text(text, encoding="utf-8")
    return root


def test_a_missing_or_empty_project_folder_gives_the_built_in_devices(tmp_path: Path) -> None:
    for folder in (tmp_path / "devices", tmp_path):
        catalog = merged(folder)
        assert (catalog.drivers, catalog.folders, catalog.errors, catalog.replaced) == (
            BUILTIN.drivers, BUILTIN.folders, {}, ())


def test_project_devices_join_the_menu_in_order_and_run_their_driver_module(tmp_path: Path) -> None:
    project = device(device(tmp_path, "desk", {**DESK, "driver.py": LIGHTS}), "notes", {"readme.md": ""})
    catalog = merged(project)
    assert list(catalog.drivers) == ["lcxl3", "desk", "mft", "minilab3", "mpd218", GENERIC]
    desk = catalog.drivers["desk"]
    assert type(desk).__name__ == "Desk" and isinstance(desk, Driver) and desk.SUPPORT.floors == {"fader": 0.3}
    assert catalog.profile("desk") == project / "desk" / "profile.tsv"
    assert catalog.profile("lcxl3") == FOLDER / "lcxl3" / "profile.tsv"


def test_a_project_device_of_a_built_in_id_replaces_it(tmp_path: Path) -> None:
    project = tmp_path / "devices"
    shutil.copytree(FOLDER / "minilab3", project / "minilab3")
    catalog = merged(project)
    assert catalog.replaced == ("minilab3",) and catalog.folders["minilab3"] == project / "minilab3"
    replaced = catalog.drivers["minilab3"]
    assert replaced is not DEVICES["minilab3"] and type(replaced).__name__ == type(DEVICES["minilab3"]).__name__
    assert type(replaced).__module__ == "midimap.devices.loaded.minilab3"


BROKEN = {
    "table": ({"profile.tsv": PROFILE, "driver.tsv": "setting\tvalue\ncolour\tred\n"}, "setting 'colour'"),
    "profile": ({**DESK, "profile.tsv": "control\tkind\nk1\tknob\n"}, "profile"),
    "notable": ({"profile.tsv": PROFILE}, "driver.tsv is missing"),
    "none": ({**DESK, "driver.py": "X = 1\n"}, "0 subclasses of Driver"),
    "twice": ({**DESK, "driver.py": LIGHTS + "\n\nclass Other(Driver):\n    pass\n"}, "2 subclasses of Driver"),
    "missing": ({**DESK, "driver.py": "import midimap.nothing\n"}, "No module named 'midimap.nothing'"),
    "syntax": ({**DESK, "driver.py": "class (\n"}, "invalid syntax"),
    AUTOMATIC: (DESK, "reserved"),
    "Desk2": (DESK, "lowercase letters and digits"),
}


def test_a_broken_project_device_is_left_out_with_its_error_and_the_others_stay(tmp_path: Path) -> None:
    project = device(tmp_path, "desk", DESK)
    for name, (files, _) in BROKEN.items():
        device(project, name, files)
    catalog = merged(project)
    assert list(catalog.drivers) == ["lcxl3", "desk", "mft", "minilab3", "mpd218", GENERIC]
    assert sorted(catalog.errors) == sorted(BROKEN)
    assert all(text in catalog.errors[name] for name, (_, text) in BROKEN.items()), catalog.errors


def test_load_raises_what_the_catalog_reports(tmp_path: Path) -> None:
    project = device(tmp_path, "twice", BROKEN["twice"][0])
    with pytest.raises(ValueError, match="2 subclasses of Driver"):
        load(project / "twice")


def test_renamed_moves_the_midimap_imports_of_a_source_to_another_package() -> None:
    assert renamed(LIGHTS, "_midimap").startswith("from _midimap.drivers.driver import Driver\n")
    assert renamed('NAME = "midimap"\nimport midimapping\n', "_midimap") == 'NAME = "midimap"\nimport midimapping\n'


def test_auto_takes_the_first_device_in_menu_order_whose_ports_are_present() -> None:
    xl3, minilab = (BUILTIN.choose(AUTOMATIC, *names) for names in (XL3, MINILAB))
    assert (xl3, minilab) == (("lcxl3", []), ("minilab3", []))
    both = BUILTIN.choose(AUTOMATIC, XL3[0] + MINILAB[0], XL3[1] + MINILAB[1])
    assert both == ("lcxl3", ["minilab3"])


def test_auto_without_a_device_present_is_the_generic_driver() -> None:
    assert BUILTIN.choose(AUTOMATIC, [], []) == (GENERIC, [])
    assert BUILTIN.choose(AUTOMATIC, ["loopMIDI Port", "MIDIIN2 (Minilab3)"], ["MIDIOUT2 (Minilab3)"]) == (GENERIC, [])


def test_an_explicit_driver_is_itself_and_one_not_in_the_menu_is_refused() -> None:
    assert BUILTIN.choose("mpd218", *XL3) == ("mpd218", [])
    assert BUILTIN.choose(GENERIC, *MINILAB) == (GENERIC, [])
    with pytest.raises(ValueError, match="Driver desk: no such device"):
        BUILTIN.choose("desk", *XL3)


def test_auto_finds_a_project_device_by_its_port(tmp_path: Path) -> None:
    catalog = merged(device(tmp_path, "desk", DESK))
    assert catalog.choose(AUTOMATIC, ["DESK"], ["DESK"]) == ("desk", [])
