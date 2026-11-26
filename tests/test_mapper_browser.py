"""The Python side of the browser host (`midi/mapper/browser`): the bridge on JSON inputs, as the worker runtime drives
it. The traces through the whole host: `web/scripts/bridge.ts`."""
from __future__ import annotations

import json
from typing import Any

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.browser.bridge import Bridge

FLAGS = {"Active": True, "Followselection": False, "Followclosegaps": True, "Changemarks": True,
         "Paneldriveinedit": True, "Panelhardwarepositions": True}
FIELDS = {"page": 1, "layer": 1, "preset": "", "mode": "edit"}
PARAMS = [{"id": "synth/osc:pitch", "label": "Pitch", "style": "float", "value": 0.25},
          {"id": "synth/osc:shape", "label": "Shape", "style": "menu", "options": ["sine", "saw"], "value": 1}]
MAP = "control\ttarget\nk1\tsynth/osc:pitch\n"
DAW_ON = [0x9F, 12, 127]


def bridge(stored_map: str = MAP, files: dict[str, str] | None = None) -> Bridge:
    stored = {"map": stored_map, "files": files or {}, "fields": FIELDS}
    config = {"driver": "lcxl3", "relative": False, "flags": FLAGS, "stored": stored, "params": PARAMS,
              "active": None}
    return Bridge(json.dumps(config))


def run(host: Bridge, kind: str, now: float = 1.0, **fields: Any) -> list[dict[str, Any]]:
    return json.loads(host.handle(json.dumps({"kind": kind, "now": now, **fields})))


def kinds(outputs: list[dict[str, Any]], kind: str) -> list[dict[str, Any]]:
    return [output for output in outputs if output["kind"] == kind]


def started() -> Bridge:
    """A bridge whose device opened its ports and answered the start."""
    host = bridge()
    run(host, "load")
    run(host, "opened", id=1, connected=True, note="")
    run(host, "midi", now=1.1, message=DAW_ON, time=1.1)
    run(host, "frame")
    return host


def test_the_load_asks_the_page_to_open_the_ports_of_the_driver() -> None:
    (opening,) = kinds(run(bridge(), "load"), "open")
    assert opening == {"kind": "open", "id": 1, "ports": ["MIDIIN2 (LCXL3 1 MIDI)", "MIDIOUT2 (LCXL3 1 MIDI)"]}


def test_the_ports_opened_start_the_device_and_its_answer_makes_it_ready() -> None:
    host = bridge()
    run(host, "load")
    outputs = run(host, "opened", id=1, connected=True, note="")
    assert kinds(outputs, "device")[0]["messages"][:2] == [[0x9F, 12, 0], [0x9F, 12, 127]]
    assert kinds(outputs, "status") == [{"kind": "status", "status": "waiting for the device"}]
    assert kinds(run(host, "midi", now=1.1, message=DAW_ON, time=1.1), "status")[0]["status"] == "ready"


def test_a_note_of_the_page_shows_in_place_of_the_status_and_nothing_is_sent() -> None:
    host = bridge()
    run(host, "load")
    outputs = run(host, "opened", id=1, connected=False, note="no Web MIDI with SysEx: Permission denied")
    assert kinds(outputs, "status")[-1]["status"] == "no Web MIDI with SysEx: Permission denied"
    assert not kinds(outputs, "device")


def test_the_answer_to_an_earlier_open_request_is_ignored() -> None:
    host = bridge()
    run(host, "load")
    run(host, "reconnect")
    assert not kinds(run(host, "opened", id=1, connected=True, note=""), "device")


def test_a_reconnect_reopens_the_ports_when_its_timer_is_due() -> None:
    host = started()
    outputs = run(host, "reconnect")
    (timer,) = kinds(outputs, "later")
    assert kinds(outputs, "close") and timer["seconds"] == 0.5
    assert kinds(run(host, "fire", id=timer["id"]), "open")[0]["id"] == timer["id"] + 1


def test_a_control_writes_its_target_for_the_page() -> None:
    (written,) = kinds(run(started(), "midi", message=[0xBF, 13, 127], time=1.2), "write")
    assert written["values"] == {"synth/osc:pitch": 1.0}


def test_values_of_the_page_light_the_device_and_are_not_written_back() -> None:
    outputs = run(started(), "values", values={"synth/osc:pitch": 0.75})
    assert kinds(outputs, "device") and not kinds(outputs, "write")


def test_params_of_the_page_keep_their_handles_while_their_targets_stay() -> None:
    host = started()
    handle = host.targets.find(["synth/osc:pitch"])["synth/osc:pitch"]
    run(host, "params", params=[*PARAMS, {"id": "synth/fx:mix", "label": "Mix", "style": "float", "value": 0}])
    assert host.targets.find(["synth/osc:pitch"])["synth/osc:pitch"] is handle
    assert [owner.path for owner in host.targets.owners] == ["synth/osc", "synth/fx"]


def test_a_param_of_an_unknown_style_is_refused() -> None:
    with pytest.raises(ValueError, match="style 'knob'"):
        run(started(), "params", params=[{"id": "a:b", "label": "B", "style": "knob", "value": 0}])


def test_a_connected_panel_gets_the_bindings_and_the_state_at_the_end_of_the_frame_then_only_changes() -> None:
    host = started()
    assert kinds(run(host, "connect"), "frame") == [{"kind": "frame"}]
    pages = kinds(run(host, "frame"), "page")
    assert [page["message"]["type"] for page in pages] == ["bindings", "state"]
    assert not kinds(run(host, "frame"), "page")
    outputs = run(host, "midi", message=[0xBF, 13, 0], time=1.2) + run(host, "midi", message=[0xBF, 13, 9], time=1.2)
    assert len(kinds(outputs, "frame")) == 1
    assert [page["message"]["type"] for page in kinds(run(host, "frame"), "page")] == ["state"]


def test_an_edit_mirrors_the_map_and_steps_the_history() -> None:
    host = started()
    run(host, "panel", message={"type": "select", "controls": ["k1"]})
    outputs = run(host, "panel", message={"type": "act", "action": "remove", "target": {"kind": "control", "name": "k1"},
                                          "control": "", "insert": False, "page": 0})
    assert "synth/osc:pitch" not in kinds(outputs, "stored")[0]["map"]
    assert kinds(outputs, "history")[0]["undo"] is not None
    assert "synth/osc:pitch" in kinds(run(host, "history", step="undo"), "stored")[0]["map"]


def test_a_new_preset_mirrors_its_files_and_the_field() -> None:
    (stored,) = kinds(run(started(), "act", action="preset.new"), "stored")
    assert {"_live.map.tsv", "preset01.map.tsv", "preset01.values.tsv"} <= set(stored["files"])
    assert stored["fields"]["preset"] == "preset01"


def test_an_invalid_map_shows_as_the_status_and_opens_nothing() -> None:
    outputs = run(bridge("control\tnothing\n"), "load")
    assert not kinds(outputs, "open") and kinds(outputs, "status")


def test_a_bind_call_binds_as_a_drop_with_one_undo_step() -> None:
    outputs = run(started(), "bind", targets=["synth/osc:shape"], control="k2")
    assert "k2\tsynth/osc:shape" in kinds(outputs, "stored")[0]["map"]
    assert kinds(outputs, "history")[0]["undo"] is not None


def test_opening_the_params_of_a_control_reveals_their_owner() -> None:
    message = {"type": "open", "target": {"kind": "control", "name": "k1"}}
    assert kinds(run(started(), "panel", message=message), "reveal") == [{"kind": "reveal", "owners": ["synth/osc"]}]
