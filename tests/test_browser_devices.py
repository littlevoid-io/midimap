"""The device of the browser host (`browser/bridge.py`): the device the config names, the first without one, a device
not shipped refused, and a device of tables only (a folder with a profile and a driver table) on fake ports."""
from __future__ import annotations

from pathlib import Path

import pytest  # type: ignore[import-not-found]

import midimap.devices.catalog as catalog
from midimap.drivers.generic import Generic

from .test_browser import bridge, kinds, run

# A device of tables only: its ports named `DESK <n>`, the second USB port first; it needs no answer.
PROFILE = "control\tkind\trow\tcol\tsource\tindex\nk1\tencoder\t1\t1\tch1ctrl1\t1\n"
TABLE = "setting\tvalue\nname\tDesk\nport\tDESK\nrole\tMIDIIN2 MIDIOUT2\nexclude\tMIDIOUT3\nstart\tB0 7F 01\n"
INPUTS = ["DESK 1 MIDI", "MIDIIN2 (DESK 1 MIDI)", "LCXL3 1 MIDI"]
OUTPUTS = ["DESK 1 MIDI", "MIDIOUT2 (DESK 1 MIDI)", "MIDIOUT3 (DESK 1 MIDI)"]
PAIR = ["MIDIIN2 (DESK 1 MIDI)", "MIDIOUT2 (DESK 1 MIDI)"]


@pytest.fixture
def desk(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The device folder `desk` beside the shipped ones, found by the catalog."""
    (tmp_path / "desk").mkdir()
    (tmp_path / "desk" / "profile.tsv").write_text(PROFILE, encoding="utf-8")
    (tmp_path / "desk" / "driver.tsv").write_text(TABLE, encoding="utf-8")
    monkeypatch.setattr(catalog, "FOLDER", tmp_path)
    monkeypatch.setitem(catalog.DEVICES, "desk", catalog.discover(tmp_path)["desk"])


@pytest.mark.usefixtures("desk")
def test_a_device_of_tables_only_finds_its_ports_by_name_starts_and_writes_its_target() -> None:
    host = bridge(device="desk")
    assert isinstance(host.device.driver, Generic) and [control.name for control in host.profile] == ["k1"]
    run(host, "load")
    (opening,) = kinds(run(host, "scanned", id=1, inputs=INPUTS, outputs=OUTPUTS, note=""), "open")
    assert opening["ports"] == PAIR
    outputs = run(host, "opened", id=opening["id"], connected=True, note="")
    assert [0xB0, 0x7F, 1] in kinds(outputs, "device")[0]["messages"]
    assert kinds(outputs, "status")[-1]["status"] == "ready"
    (written,) = kinds(run(host, "midi", now=1.1, message=[0xB0, 1, 127], time=1.1), "write")
    assert written["values"] == {"synth/osc:pitch": 1.0}


def test_without_a_device_the_first_runs_and_a_device_not_shipped_is_refused() -> None:
    assert bridge(device=None).device.driver is catalog.DEVICES["lcxl3"]
    with pytest.raises(ValueError, match="device 'generic' is not one of the devices shipped"):
        bridge(device="generic")
