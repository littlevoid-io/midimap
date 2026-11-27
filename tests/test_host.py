"""The core host (`core/host.py`) on the ports in memory (`edit_world.py`, `preset_world.py`): device input to a
target and its feedback, the messages of a page (`core/messages.py`) as edits, recalls, copy and paste, drops and
dialogs, and the `state` and `bindings` messages the pages get."""
from __future__ import annotations

from typing import TYPE_CHECKING, cast

import littlelib.midi.mapper.drivers.lcxl3 as lcxl3
import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.core.drops import Dropped
from littlelib.midi.mapper.core.events import Input
from littlelib.midi.mapper.core.messages import bindingsOf, receive
from littlelib.midi.mapper.core.rows import Row
from littlelib.midi.mapper.drivers.generic import Report

from .edit_world import Desk
from .preset_world import World

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.protocol import Act, Snapshot, ToHost

ROWS = [Row("k1", "noise1:Amp"), Row("k2", "noise1:Seed")]


@pytest.fixture
def desk() -> Desk:
    return Desk(ROWS, noise1={"Amp": 0.0, "Seed": 0.5})


def act(action: str, kind: str, name: str = "") -> Act:
    """The action `action` on the target of `kind` and `name`, on page 1."""
    return cast("Act", {"type": "act", "action": action, "target": {"kind": kind, "name": name}, "control": "",
                        "insert": False, "page": 1})


def state(desk: Desk) -> Snapshot:
    """The last `state` message the pages got, once the frame ended."""
    desk.surface.end()
    found = next(message for message in reversed(desk.surface.messages) if message["type"] == "state")
    assert found["type"] == "state"
    return found


def test_device_input_writes_the_target_and_its_feedback_reaches_the_device(desk: Desk) -> None:
    desk.device.sent.clear()
    assert desk.host.input(Input("k1", 0.25)) == []
    shown = next(state for state in desk.host.session.states(desk.host.read) if state.control == "k1")
    k1 = next(control for control in desk.host.controls if control.name == "k1")
    assert (desk.registry.owners[0].pars["Amp"].value, shown.position) == (0.25, 0.25)
    assert lcxl3.text(k1.index or 0, 1, shown.text) in desk.device.sent
    assert next(row for row in desk.surface.cells if row[0] == "k1")[12] == shown.text


def test_a_device_report_is_decoded_by_the_driver_in_use(desk: Desk) -> None:
    assert desk.host.decode((0x9F, 0x0C, 127)) == Report("daw", 127)


def test_no_feedback_reaches_a_device_that_is_not_ready(desk: Desk) -> None:
    desk.host.connection.ready, desk.device.sent = False, []
    desk.host.forget()
    desk.host.input(Input("k1", 0.5))
    assert desk.device.sent == []


def test_an_edit_message_is_applied_as_one_undo_step(desk: Desk) -> None:
    receive(desk.host, act("remove", "control", "k1"))
    assert desk.map.rows == [Row("k2", "noise1:Seed")]
    desk.history.undo()
    assert desk.map.rows == ROWS


def test_a_recall_message_applies_the_preset_and_sends_the_state() -> None:
    world = World(ROWS)
    world.write("intro", [Row("k3", "geo1:Tx")], {"geo1:Tx": "0.7"})
    receive(world.host, act("recall", "preset", "intro"))
    world.surface.end()
    assert (world.map.rows, world.geo.pars["Tx"].value, world.presets.current) == ([Row("k3", "geo1:Tx")], 0.7, "intro")
    message = world.surface.messages[-1]
    assert message["type"] == "state" and message["preset"] == "intro"


def test_a_copy_of_the_selection_is_pasted_from_the_selected_control_as_one_undo_step(desk: Desk) -> None:
    messages: list[ToHost] = [{"type": "select", "controls": ["k1"]}, act("copy", "selection"),
                              {"type": "select", "controls": ["k5"]}, act("paste", "selection")]
    for message in messages:
        receive(desk.host, message)
    assert desk.map.rows == [*ROWS, Row("k5", "noise1:Amp", 1)]
    assert len(desk.history.steps) == 1


def test_the_state_message_holds_the_selection_the_mode_and_the_device(desk: Desk) -> None:
    receive(desk.host, {"type": "select", "controls": ["k2", "k1"]})
    receive(desk.host, {"type": "switch", "mode": "perform"})
    desk.host.sendState()
    found = state(desk)
    k1 = next(control for control in found["controls"] if control["control"] == "k1")
    assert (found["selected"], found["mode"], found["device"], found["page"]) == (["k2", "k1"], "perform",
                                                                                    lcxl3.NAME, 1)
    assert (k1["target"], found["presets"], found["preset"]) == ("noise1:Amp", [], "")


def test_a_drive_of_the_page_writes_in_perform_only(desk: Desk) -> None:
    amp = desk.registry.owners[0].pars["Amp"]
    receive(desk.host, {"type": "drive", "control": "k1", "value": 0.4})
    receive(desk.host, {"type": "switch", "mode": "perform"})
    assert (amp.value, desk.store.mode) == (0.0, "perform")
    receive(desk.host, {"type": "drive", "control": "k1", "value": 0.4})
    assert amp.value == pytest.approx(0.4)


def test_the_bindings_message_lists_the_bindings_of_every_page(desk: Desk) -> None:
    found = bindingsOf(desk.host)
    assert [(bound["page"], bound["control"], bound["target"]) for bound in found["bindings"]] == [
        (1, "k1", "noise1:Amp"), (1, "k2", "noise1:Seed")]


def test_a_hit_binds_what_was_dropped_and_a_preview_answers_without_an_edit(desk: Desk) -> None:
    seed = desk.registry.owners[0].pars["Seed"]
    desk.host.drags.drop(Dropped([seed], []), 0.5, 0.5)
    assert desk.surface.panel == [{"type": "locate", "id": 1, "u": 0.5, "v": 0.5}]
    desk.host.drags.hover(Dropped([seed], []))
    receive(desk.host, {"type": "preview", "id": 7, "edit": {"type": "drop", "control": "k6", "insert": False}})
    assert (desk.surface.messages[-1]["type"], desk.history.steps) == ("changes", [])
    receive(desk.host, {"type": "hit", "id": 1, "control": "k6", "insert": False})
    assert Row("k6", "noise1:Seed", 1) in [row._replace(color=None) for row in desk.map.rows]


def test_open_opens_the_dialog_of_each_operator_a_target_drives_once(desk: Desk) -> None:
    receive(desk.host, {"type": "select", "controls": ["k1", "k2"]})
    receive(desk.host, {"type": "open", "target": {"kind": "selection", "name": ""}})
    assert desk.registry.opened == [desk.registry.owners[0]]


def test_an_action_of_the_program_sends_the_state_only_when_it_changed_what_the_pages_show(desk: Desk) -> None:
    desk.host.sendState()
    desk.surface.end()
    desk.surface.messages = []
    desk.host.act("page.previous")
    desk.surface.end()
    assert desk.surface.messages == []
    desk.host.act("page.next")
    desk.surface.end()
    assert (desk.store.page, [message["type"] for message in desk.surface.messages]) == (2, ["bindings", "state"])


def test_a_relight_sends_every_state_and_the_title_again(desk: Desk) -> None:
    desk.device.sent = []
    desk.host.flush()
    assert desk.device.sent == []
    desk.host.relight()
    assert len(desk.device.sent) > 2
