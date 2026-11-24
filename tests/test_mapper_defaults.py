"""Default bindings of the mapper: declared by the profile, the rows of a new map, brought back by a restore."""
from __future__ import annotations

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.core.actions import SHIFTED
from littlelib.midi.mapper.core.automap import Group, cleared
from littlelib.midi.mapper.core.defaults import defaults, restored
from littlelib.midi.mapper.core.profile import PROFILE_COLUMNS, parseProfile
from littlelib.midi.mapper.core.rows import Row
from mapper_helpers import lcxl3

CONTROLS = lcxl3()
PAGEUP, PAGEDOWN = Row("pageup", "page.previous"), Row("pagedown", "page.next")


def test_the_xl3_profile_declares_shift_layer_and_shift_bindings_of_the_page_and_track_buttons() -> None:
    assert {control.name: control.defaults for control in CONTROLS if control.defaults} == {
        "pageup": ((1, "page.previous"), (SHIFTED, "page.first")),
        "pagedown": ((1, "page.next"), (SHIFTED, "page.last")),
        "trackleft": ((SHIFTED, "layer.previous"),), "trackright": ((SHIFTED, "layer.next"),),
        "shift": ((1, "layer.shift"),)}
    assert defaults(CONTROLS) == [PAGEUP, Row("pageup", "page.first", layer=SHIFTED), PAGEDOWN,
                                  Row("pagedown", "page.last", layer=SHIFTED),
                                  Row("trackleft", "layer.previous", layer=SHIFTED),
                                  Row("trackright", "layer.next", layer=SHIFTED), Row("shift", "layer.shift")]


def test_a_profile_without_the_column_has_no_defaults() -> None:
    controls = parseProfile([list(PROFILE_COLUMNS[:12]), ["k1", "encoder", "1", "3", "ch1ctrl1", "1"]])
    assert defaults(controls) == []


def test_a_default_can_be_a_parameter() -> None:
    line = ["k1", "encoder", "1", "3", "ch1ctrl1", "1", *["-"] * 6, "geo1:Tx"]
    assert defaults(parseProfile([list(PROFILE_COLUMNS), line])) == [Row("k1", "geo1:Tx")]


@pytest.mark.parametrize("line, message", [
    (["k1", "encoder", "1", "3", "ch1ctrl1", "1", *["-"] * 6, "page.jump"], "default 'page.jump'"),
    (["mode", "fixed", "7", "1", "-", "-", *["-"] * 6, "page.next"], "default 'page.next'"),
    (["b1", "button", "1", "3", "ch1ctrl1", "1", *["-"] * 6, "page.next 2=page.jump"], "default 'page.jump'"),
    (["b1", "button", "1", "3", "ch1ctrl1", "1", *["-"] * 6, "up=page.first"], "default 'page.first'"),
    (["b1", "button", "1", "3", "ch1ctrl1", "1", *["-"] * 6, "0=page.first"], "default 'page.first'"),
    (["b1", "button", "1", "3", "ch1ctrl1", "1", *["-"] * 6, "layer.0"], "default 'layer.0'"),
    (["b1", "button", "1", "3", "ch1ctrl1", "1", *["-"] * 6, "page.next 1=page.last"], "names a layer twice"),
    (["b1", "button", "1", "3", "ch1ctrl1", "1", *["-"] * 6, "shift=page.next shift=page.last"], "names a layer twice"),
])
def test_bad_defaults_raise(line: list[str], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        parseProfile([list(PROFILE_COLUMNS), line])


def test_a_restore_replaces_the_rows_of_the_control_on_every_page() -> None:
    rows = [Row("pageup", "a:X"), Row("pageup", "a:Y", 2), Row("k1", "a:Z"), PAGEDOWN]
    assert restored(rows, CONTROLS, ["pageup"]) == [Row("k1", "a:Z"), PAGEDOWN, PAGEUP]


def test_a_restore_on_a_layer_binds_the_defaults_of_that_layer() -> None:
    rows = [Row("pageup", "a:X")]
    assert restored(rows, CONTROLS, ["pageup", "pagedown", "k1"], SHIFTED) == [Row("pageup", "page.first"),
                                                                           Row("pagedown", "page.last")]
    assert restored(rows, CONTROLS, ["pageup", "trackleft"], 2) == rows
    assert restored([], CONTROLS, ["shift"], 2) == []


def test_a_restore_binds_a_cleared_control_and_leaves_controls_without_a_default() -> None:
    rows = [Row("k1", "a:Z")]
    assert restored(rows, CONTROLS, ["k1", "pageup", "pagedown"]) == [Row("k1", "a:Z"), PAGEUP, PAGEDOWN]


def test_a_control_at_its_default_keeps_its_look() -> None:
    rows = [Row("pageup", "page.previous", label="Back", color="ff8000", group="nav")]
    assert restored(rows, CONTROLS, ["pageup"]) == rows


def test_a_default_on_one_page_only_is_not_the_default() -> None:
    rows = [Row("pageup", "page.previous", 1)]
    assert restored(rows, CONTROLS, ["pageup"]) == [PAGEUP]


def test_a_pinned_control_keeps_its_rows() -> None:
    rows = [Row("pageup", "a:X", pin=True), Row("pagedown", "page.next", pin=True)]
    assert restored(rows, CONTROLS, ["pageup", "pagedown"]) == rows


def test_an_auto_group_loses_the_rows_of_a_control_on_every_page() -> None:
    group = Group("geo1", "b1", 1, (Row("b1", "geo1:On", 1), Row("b1", "geo1:Off", 2), Row("b2", "geo1:Go", 1)))
    left = cleared(group, "b1", None)
    assert left.rows == (Row("b2", "geo1:Go", 1),)
    assert left.cleared == {"geo1:On", "geo1:Off"}
