"""The devices and drivers of the catalog (`devices/catalog.py`) and what each supports (`SUPPORT`): relative encoders,
LED floors, port naming; the default first; devices found by folder, with or without a driver module. The pars of the
COMP made from it: `test_support.py`."""
from __future__ import annotations

from pathlib import Path

import pytest  # type: ignore[import-not-found]

import midimap.devices.lcxl3.driver as lcxl3
from midimap.devices.catalog import (
    DEVICES,
    DRIVERS,
    FLOORS,
    RELATIVE,
    SUPPORTS,
    discover,
    lit,
    profile,
)
from midimap.drivers.driver import Driver
from midimap.drivers.support import Naming, Support

# A device of tables only: a profile and a driver table that names its ports.
DESK = {"profile.tsv": "control\tkind\trow\tcol\tsource\tindex\nk1\tencoder\t1\t1\tch1ctrl1\t1\n",
        "driver.tsv": "setting\tvalue\nname\tDesk\nport\tDESK\nrole\tDAW DAW\nexclude\tDIN\n"}


def folder(root: Path, name: str, files: dict[str, str]) -> Path:
    (root / name).mkdir()
    for file, text in files.items():
        (root / name / file).write_text(text, encoding="utf-8")
    return root


def test_only_the_xl3_has_relative_encoders_and_led_floors() -> None:
    assert (RELATIVE, lit("encoder"), lit("button"), lit("fader")) == (("lcxl3",), ("lcxl3",), ("lcxl3",), ())
    assert FLOORS == {"encoder": 0.15, "button": 0.15}
    assert SUPPORTS["generic"] == Support("Generic (no LEDs)")


def test_the_default_device_comes_first_then_the_generic_driver_and_only_devices_find_their_ports() -> None:
    assert list(DRIVERS) == [*DEVICES, "generic"] and next(iter(DEVICES)) == "lcxl3"
    assert SUPPORTS["lcxl3"].naming == Naming("LCXL3", (("MIDIIN2", "MIDIOUT2"), ("DAW", "DAW")),
                                              ("MIDIOUT3", "MIDIOUT4"))
    assert SUPPORTS["generic"].naming is None
    assert type(DEVICES["lcxl3"]) is lcxl3.LaunchControl and DEVICES["lcxl3"].NAME == "Launch Control XL 3"
    assert profile("lcxl3").is_file()


def test_a_device_of_tables_only_runs_on_the_generic_driver_found_by_its_folder(tmp_path: Path) -> None:
    found = discover(folder(folder(tmp_path, "desk", DESK), "notes", {"readme.md": ""}))
    (desk,) = found.values()
    assert list(found) == ["desk"] and type(desk) is Driver
    assert desk.SUPPORT == Support("Desk", naming=Naming("DESK", (("DAW", "DAW"),), ("DIN",)))


def test_a_device_without_a_driver_table_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="driver.tsv is missing"):
        discover(folder(tmp_path, "desk", {"profile.tsv": DESK["profile.tsv"]}))
