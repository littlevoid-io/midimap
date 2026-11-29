"""The automatic device of the browser host (`device` `auto`, `browser/bridge.py`): chosen at the answer of the first
scan by the port names (`Catalog.choose`), the inputs held until then; `generic` without a match, sought again at each
retry; chosen again after a reconnect. A device the app chose is never sought."""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest  # type: ignore[import-not-found]

from midimap.core.connection import NOT_CONNECTED, SETTLE
from midimap.core.retry import FIRST

from .test_browser import INPUTS, MISSING, OUTPUTS, bridge, kinds, run
from .test_browser_devices import DESK, folder

if TYPE_CHECKING:
    from midimap.browser.bridge import Bridge

XL3 = {"inputs": INPUTS, "outputs": OUTPUTS}
MINILAB = {"inputs": ["Minilab3", "MIDIIN2 (Minilab3)"], "outputs": ["Minilab3", "MIDIOUT2 (Minilab3)"]}
BOTH = {"inputs": MINILAB["inputs"] + INPUTS, "outputs": MINILAB["outputs"] + OUTPUTS}
NONE: dict[str, list[str]] = {"inputs": ["loopMIDI Port"], "outputs": ["loopMIDI Port"]}
DESK_PORTS = {"inputs": ["DESK 1 MIDI"], "outputs": ["DESK 1 MIDI"]}


def scanned(host: Bridge, request: int, ports: dict[str, list[str]]) -> list[dict[str, Any]]:
    return run(host, "scanned", id=request, note="", **ports)


def chosen(ports: dict[str, list[str]], project: Path = MISSING) -> tuple[Bridge, list[dict[str, Any]]]:
    """An automatic bridge loaded on `ports`, and the outputs of the answer to its first scan."""
    host = bridge(device="auto", project=project)
    assert kinds(run(host, "load"), "scan") == [{"kind": "scan", "id": 1}]
    return host, scanned(host, 1, ports)


@pytest.mark.parametrize(("ports", "device"), [(XL3, "lcxl3"), (MINILAB, "minilab3"), (BOTH, "lcxl3")])
def test_the_first_device_with_a_port_pair_is_taken_and_its_ports_are_found(ports: dict[str, list[str]],
                                                                          device: str) -> None:
    host, outputs = chosen(ports)
    assert host.devices.used == device and host.devices.profile
    assert kinds(outputs, "scan") == [{"kind": "scan", "id": 2}]


def test_without_a_device_of_the_ports_the_generic_driver_runs_and_the_panel_loads() -> None:
    host, outputs = chosen(NONE)
    assert (host.devices.used, host.devices.profile) == ("generic", [])
    assert kinds(outputs, "open")[0]["ports"] == ["", ""]
    run(host, "connect")
    pages = [page["message"] for page in kinds(run(host, "frame"), "page")]
    assert [page["type"] for page in pages] == ["welcome", "bindings", "state"]
    assert pages[2]["device"] == host.device.driver.NAME == "MIDI controller"


def test_inputs_before_the_choice_wait_for_it_and_are_handled_in_order() -> None:
    host = bridge(device="auto")
    run(host, "load")
    early = run(host, "connect") + run(host, "bind", targets=["synth/osc:shape"], control="k2")
    assert not kinds(early, "page") and not kinds(early, "stored") and host.held is not None
    outputs = scanned(host, 1, XL3)
    assert "k2\tsynth/osc:shape" in kinds(outputs, "stored")[0]["map"] and host.held is None
    assert [page["message"]["type"] for page in kinds(run(host, "frame"), "page")] == ["welcome", "bindings", "state"]


def reconnected(host: Bridge, ports: dict[str, list[str]]) -> list[dict[str, Any]]:
    """A device change settled; the outputs of the answer to the scan it asks for."""
    (timer,) = [timer for timer in kinds(run(host, "reconnect"), "later") if timer["seconds"] == SETTLE]
    (scan,) = kinds(run(host, "fire", now=2.0, id=timer["id"]), "scan")
    return scanned(host, scan["id"], ports)


def test_a_reconnect_chooses_again_and_another_device_loads_its_profile() -> None:
    host, _ = chosen(XL3)
    profile = host.devices.profile
    assert kinds(reconnected(host, XL3), "scan") and host.devices.profile is profile
    outputs = reconnected(host, MINILAB)
    assert host.devices.used == "minilab3" and host.devices.profile is not profile and kinds(outputs, "scan")


def test_a_device_folder_of_the_app_is_chosen_by_its_ports(tmp_path: Path) -> None:
    host, _ = chosen(DESK_PORTS, folder(tmp_path, "desk", DESK))
    assert host.devices.used == "desk" and [control.name for control in host.devices.profile] == ["k1"]


def absent() -> tuple[Bridge, list[dict[str, Any]]]:
    """An automatic bridge that found no device, and the outputs once its empty ports opened."""
    host, outputs = chosen(NONE)
    (request,) = kinds(outputs, "open")
    return host, run(host, "opened", id=request["id"], connected=True, note="")


def retried(host: Bridge, timer: dict[str, Any], now: float, ports: dict[str, list[str]]) -> list[dict[str, Any]]:
    """The retry `timer` fired at `now`; the outputs of the answer to the scan it asks for."""
    (scan,) = kinds(run(host, "fire", now=now, id=timer["id"]), "scan")
    return scanned(host, scan["id"], ports)


def test_no_device_found_shows_not_connected_and_is_sought_after_delays_that_double() -> None:
    host, outputs = absent()
    assert kinds(outputs, "status")[-1]["status"] == NOT_CONNECTED and host.device.missing()
    (timer,) = kinds(outputs, "later")
    (again,) = kinds(retried(host, timer, 2.0, NONE), "later")
    assert (timer["seconds"], again["seconds"], host.devices.used) == (FIRST, 2 * FIRST, "generic")
    outputs = retried(host, again, 4.0, XL3)
    assert host.devices.used == "lcxl3" and host.devices.profile and not host.device.missing()
    assert kinds(outputs, "scan") and not kinds(outputs, "later")


def test_reconnect_off_stops_the_seeks_and_on_starts_them_from_the_first_delay() -> None:
    host, outputs = absent()
    (timer,) = kinds(outputs, "later")
    run(host, "flag", name="Autoreconnect", value=False)
    assert not kinds(run(host, "fire", now=2.0, id=timer["id"]), "scan")
    (again,) = kinds(run(host, "flag", name="Autoreconnect", value=True), "later")
    assert again["seconds"] == FIRST and kinds(run(host, "fire", now=3.0, id=again["id"]), "scan")


def test_the_generic_device_chosen_by_the_app_is_ready_and_never_sought() -> None:
    host = bridge(device="generic")
    (request,) = kinds(run(host, "load"), "open")
    outputs = run(host, "opened", id=request["id"], connected=True, note="")
    assert kinds(outputs, "status")[-1]["status"] == "ready" and not kinds(outputs, "later")
    assert not host.device.missing()


def test_a_device_chosen_by_the_app_is_kept_at_its_retries() -> None:
    host = bridge(device="lcxl3")
    run(host, "load")
    (timer,) = kinds(scanned(host, 1, NONE), "later")
    retried(host, timer, 2.0, MINILAB)
    assert host.devices.used == "lcxl3" and not host.device.missing()
