"""The Python side of the browser host (`midimap/browser`): the bridge on JSON inputs, as the worker runtime drives
it. The traces through the whole host: `web/scripts/bridge.ts`."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest  # type: ignore[import-not-found]

from midimap.browser.bridge import Bridge

FLAGS = {"Active": True, "Autoreconnect": True, "Followselection": False, "Followclosegaps": True, "Dropinsequence": False,
         "Encodersteps": False, "Changemarks": True, "Paneldriveinedit": True, "Panelhardwarepositions": True}
FIELDS = {"page": 1, "layer": 1, "preset": "", "mode": "edit"}
PARAMS = [{"id": "synth/osc:pitch", "label": "Pitch", "style": "float", "value": 0.25},
          {"id": "synth/osc:shape", "label": "Shape", "style": "menu", "options": ["sine", "saw"], "value": 1}]
MAP = "control\ttarget\nk1\tsynth/osc:pitch\n"
DAW_ON = [0x9F, 12, 127]
# The ports of one XL3 as Web MIDI on Windows lists them, and the pair the host finds first.
INPUTS = ["LCXL3 1 MIDI", "MIDIIN2 (LCXL3 1 MIDI)"]
OUTPUTS = ["LCXL3 1 MIDI", "MIDIOUT2 (LCXL3 1 MIDI)", "MIDIOUT3 (LCXL3 1 MIDI)", "MIDIOUT4 (LCXL3 1 MIDI)"]
DAW_PORTS = ["MIDIIN2 (LCXL3 1 MIDI)", "MIDIOUT2 (LCXL3 1 MIDI)"]
# No device folders of the app.
MISSING = Path(__file__).parent / "missing"


def bridge(stored_map: str = MAP, ports: tuple[str, str] = ("", ""), device: str = "lcxl3",
           project: Path = MISSING) -> Bridge:
    """A bridge of `device` on the map `stored_map`; `ports` set by the app (both empty: found by name); the app's
    device folders in `project`."""
    stored = {"map": stored_map, "files": {}, "fields": FIELDS}
    config = {"device": device, "relative": False, "ports": ports, "flags": FLAGS, "stored": stored,
              "params": PARAMS, "active": None}
    return Bridge(json.dumps(config), project)


def run(host: Bridge, kind: str, now: float = 1.0, **fields: Any) -> list[dict[str, Any]]:
    return json.loads(host.handle(json.dumps({"kind": kind, "now": now, **fields})))


def kinds(outputs: list[dict[str, Any]], kind: str) -> list[dict[str, Any]]:
    return [output for output in outputs if output["kind"] == kind]


def started() -> Bridge:
    """A bridge whose device opened its ports and answered the start."""
    host = loaded()
    run(host, "opened", id=2, connected=True, note="")
    run(host, "midi", now=1.1, message=DAW_ON, time=1.1)
    run(host, "frame")
    return host


def loaded() -> Bridge:
    """A bridge whose page answered the scan of its load: the DAW pair is asked to open (request 2)."""
    host = bridge()
    run(host, "load")
    run(host, "scanned", id=1, inputs=INPUTS, outputs=OUTPUTS, note="")
    return host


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
    assert [owner.path for owner in host.targets.owners] == ["synth", "synth/osc", "synth/fx"]


def test_follow_maps_the_active_folder_then_the_folders_inside_it_in_panel_order_as_one_group() -> None:
    host = started()
    folders = [{"id": f"synth/{name}", "label": name, "style": "float", "value": 0}
               for name in ("fx:mix", "fx/delay:time", "osc/lfo:rate", "fx/delay/tape:wow")]
    run(host, "flag", name="Followselection", value=True)
    run(host, "params", params=[*PARAMS, *folders])
    run(host, "active", owner="synth/fx")
    group = host.host.map.followed.group
    assert group is not None and group.key == "synth/fx"
    assert [row.target for row in group.rows] == ["synth/fx:mix", "synth/fx/delay:time", "synth/fx/delay/tape:wow"]
    run(host, "active", owner="synth")
    assert list(host.host.map.followed.offers()) == ["synth/osc:pitch", "synth/osc:shape", "synth/fx:mix",
                                                     "synth/fx/delay:time", "synth/osc/lfo:rate",
                                                     "synth/fx/delay/tape:wow"]


def test_a_param_of_an_unknown_style_is_refused() -> None:
    with pytest.raises(ValueError, match="style 'knob'"):
        run(started(), "params", params=[{"id": "a:b", "label": "B", "style": "knob", "value": 0}])


def test_a_connected_panel_gets_the_welcome_bindings_and_state_at_the_frame_end_then_only_changes() -> None:
    host = started()
    assert kinds(run(host, "connect"), "frame") == [{"kind": "frame"}]
    pages = kinds(run(host, "frame"), "page")
    assert [page["message"]["type"] for page in pages] == ["welcome", "bindings", "state"]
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
    assert not kinds(outputs, "scan") and not kinds(outputs, "open") and kinds(outputs, "status")


def test_a_bind_call_binds_as_a_drop_with_one_undo_step() -> None:
    outputs = run(started(), "bind", targets=["synth/osc:shape"], control="k2")
    assert "k2\tsynth/osc:shape" in kinds(outputs, "stored")[0]["map"]
    assert kinds(outputs, "history")[0]["undo"] is not None


def test_opening_the_params_of_a_control_reveals_their_owner() -> None:
    message = {"type": "open", "target": {"kind": "control", "name": "k1"}}
    assert kinds(run(started(), "panel", message=message), "reveal") == [{"kind": "reveal", "owners": ["synth/osc"]}]
