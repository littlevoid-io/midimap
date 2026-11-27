"""The device of the browser host (`browser/bridge.py`, `browser/devices.py`) the config names: a device of tables
only in the app's device folders on fake ports, one replacing a built-in id, a broken folder left out with its error in
the status, a device not in the menu refused. The automatic device: `test_browser_auto.py`."""
from __future__ import annotations

from typing import TYPE_CHECKING

import pytest  # type: ignore[import-not-found]

import midimap.devices.catalog as catalog
from midimap.drivers.driver import Driver

from .test_browser import bridge, kinds, run

if TYPE_CHECKING:
    from pathlib import Path

# A device of tables only: its ports named `DESK <n>`, the second USB port first; it needs no answer.
PROFILE = "control\tkind\trow\tcol\tsource\tindex\nk1\tencoder\t1\t1\tch1ctrl1\t1\n"
TABLE = "setting\tvalue\nname\tDesk\nport\tDESK\nrole\tMIDIIN2 MIDIOUT2\nexclude\tMIDIOUT3\nstart\tB0 7F 01\n"
DESK = {"profile.tsv": PROFILE, "driver.tsv": TABLE}
INPUTS = ["DESK 1 MIDI", "MIDIIN2 (DESK 1 MIDI)", "LCXL3 1 MIDI"]
OUTPUTS = ["DESK 1 MIDI", "MIDIOUT2 (DESK 1 MIDI)", "MIDIOUT3 (DESK 1 MIDI)"]
PAIR = ["MIDIIN2 (DESK 1 MIDI)", "MIDIOUT2 (DESK 1 MIDI)"]


def folder(root: Path, name: str, files: dict[str, str]) -> Path:
    """`root` with the device folder `name` of `files`."""
    (root / name).mkdir(parents=True)
    for file, text in files.items():
        (root / name / file).write_text(text, encoding="utf-8")
    return root


def test_a_device_of_tables_only_finds_its_ports_by_name_starts_and_writes_its_target(tmp_path: Path) -> None:
    host = bridge(device="desk", project=folder(tmp_path, "desk", DESK))
    assert type(host.device.driver) is Driver and [control.name for control in host.devices.profile] == ["k1"]
    run(host, "load")
    (opening,) = kinds(run(host, "scanned", id=1, inputs=INPUTS, outputs=OUTPUTS, note=""), "open")
    assert opening["ports"] == PAIR
    outputs = run(host, "opened", id=opening["id"], connected=True, note="")
    assert [0xB0, 0x7F, 1] in kinds(outputs, "device")[0]["messages"]
    assert kinds(outputs, "status")[-1]["status"] == "ready"
    (written,) = kinds(run(host, "midi", now=1.1, message=[0xB0, 1, 127], time=1.1), "write")
    assert written["values"] == {"synth/osc:pitch": 1.0}


def test_a_device_folder_of_the_app_replaces_the_built_in_device_of_its_id(tmp_path: Path) -> None:
    host = bridge(project=folder(tmp_path, "lcxl3", DESK))
    assert host.device.driver is not catalog.DEVICES["lcxl3"] and host.devices.catalog.replaced == ("lcxl3",)
    assert [control.name for control in host.devices.profile] == ["k1"]


def test_a_broken_device_folder_is_left_out_and_its_error_follows_the_status(tmp_path: Path) -> None:
    project = folder(folder(tmp_path, "desk", DESK), "pad", {"profile.tsv": PROFILE})
    host = bridge(project=project)
    assert "desk" in host.devices.catalog.drivers and "pad" not in host.devices.catalog.drivers
    outputs = run(host, "load")
    assert kinds(outputs, "status")[-1]["status"] == "devices/pad: device pad: driver.tsv is missing"


def test_an_explicit_generic_driver_has_no_profile_and_a_device_not_in_the_menu_is_refused() -> None:
    host = bridge(device="generic")
    assert host.device.driver is catalog.DRIVERS["generic"] and host.devices.profile == []
    with pytest.raises(ValueError, match="device 'desk' is not one of"):
        bridge(device="desk")
