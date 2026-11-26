"""The device of the browser host (`midi/mapper/browser/device.py`) on JSON inputs: the scan of the port names, the
pairs opened in turn, the answers of the page, reconnects. The bridge and its helpers: `test_mapper_browser.py`."""
from __future__ import annotations

from littlelib.midi.mapper.core.detection import TRY
from test_mapper_browser import (
    DAW_ON,
    DAW_PORTS,
    INPUTS,
    OUTPUTS,
    bridge,
    kinds,
    loaded,
    run,
    started,
)


def test_the_load_scans_the_ports_and_opens_the_daw_pair_found() -> None:
    host = bridge()
    assert kinds(run(host, "load"), "scan") == [{"kind": "scan", "id": 1}]
    (opening,) = kinds(run(host, "scanned", id=1, inputs=INPUTS, outputs=OUTPUTS, note=""), "open")
    assert opening == {"kind": "open", "id": 2, "ports": DAW_PORTS}


def test_ports_set_by_the_app_open_without_a_scan() -> None:
    outputs = run(bridge(ports=("a", "b")), "load")
    assert (kinds(outputs, "scan"), kinds(outputs, "open")[0]["ports"]) == ([], ["a", "b"])


def test_the_page_gets_the_ports_open_and_without_an_answer_the_next_pair_opens() -> None:
    host = loaded()
    outputs = run(host, "opened", id=2, connected=True, note="")
    (timer,) = [timer for timer in kinds(outputs, "later") if timer["seconds"] == TRY]
    assert kinds(outputs, "ports") == [{"kind": "ports", "ports": DAW_PORTS}]
    (opening,) = kinds(run(host, "fire", now=2.0, id=timer["id"]), "open")
    assert opening["ports"] == ["LCXL3 1 MIDI", "LCXL3 1 MIDI"]


def test_without_web_midi_the_scan_shows_why() -> None:
    host = bridge()
    run(host, "load")
    outputs = run(host, "scanned", id=1, inputs=[], outputs=[], note="no Web MIDI with SysEx: Permission denied")
    assert kinds(outputs, "status")[-1]["status"] == "no Web MIDI with SysEx: Permission denied"
    assert not kinds(outputs, "open")


def test_the_ports_opened_start_the_device_and_its_answer_makes_it_ready() -> None:
    host = loaded()
    outputs = run(host, "opened", id=2, connected=True, note="")
    assert kinds(outputs, "device")[0]["messages"][:2] == [[0x9F, 12, 0], [0x9F, 12, 127]]
    assert kinds(outputs, "status") == [{"kind": "status", "status": "waiting for the device"}]
    assert kinds(run(host, "midi", now=1.1, message=DAW_ON, time=1.1), "status")[0]["status"] == "ready"


def test_a_note_of_the_page_shows_in_place_of_the_status_and_nothing_is_sent() -> None:
    host = loaded()
    outputs = run(host, "opened", id=2, connected=False, note="no Web MIDI with SysEx: Permission denied")
    assert kinds(outputs, "status")[-1]["status"] == "no Web MIDI with SysEx: Permission denied"
    assert not kinds(outputs, "device")


def test_the_answer_to_an_earlier_request_is_ignored() -> None:
    host = loaded()
    run(host, "reconnect")
    assert not kinds(run(host, "opened", id=2, connected=True, note=""), "device")
    assert not kinds(run(host, "scanned", id=1, inputs=INPUTS, outputs=OUTPUTS, note=""), "open")


def test_a_reconnect_reopens_the_ports_when_its_timer_is_due() -> None:
    host = started()
    outputs = run(host, "reconnect")
    (timer,) = kinds(outputs, "later")
    assert kinds(outputs, "close") and timer["seconds"] == 0.5
    assert kinds(run(host, "fire", id=timer["id"]), "scan")[0]["id"] == timer["id"] + 1

