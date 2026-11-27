"""midimap profile and map tables. Run from the repo root: `python -m pytest modules/midimap/tests`."""
from __future__ import annotations

import pytest  # type: ignore[import-not-found]

from midimap.core.actions import SHIFTED
from midimap.core.profile import (
    FIXED,
    PROFILE_COLUMNS,
    Control,
    bindable,
    parseProfile,
    sourceName,
)
from midimap.core.rows import (
    MAP_COLUMNS,
    Row,
    parseMap,
    renamed,
    toCells,
)
from midimap.core.tables import expand

from .helpers import MIDIMAP, lcxl3, table

PROFILE = list(PROFILE_COLUMNS)
MAP = list(MAP_COLUMNS)


def test_lcxl3_profile_lists_every_control() -> None:
    controls = lcxl3()
    kinds = [control.kind for control in controls]
    assert (kinds.count("encoder"), kinds.count("fader"), kinds.count("button")) == (24, 8, 26)
    assert controls[0] == Control("k1", "encoder", 1, 3, "ch16ctrl13", 13)
    assert controls[23] == Control("k24", "encoder", 3, 10, "ch16ctrl36", 36)
    assert {control.name: control.index for control in controls}["shift"] is None


def test_ranges_expand_together() -> None:
    assert expand("k[1-3]") == ["k1", "k2", "k3"]
    assert expand("solo") == ["solo"]
    controls = parseProfile([PROFILE, ["p[1-2]", "button", "1", "[4-5]", "ch10n[37-38]", "-"]])
    assert controls == [Control("p1", "button", 1, 4, "ch10n37", None), Control("p2", "button", 1, 5, "ch10n38", None)]


def test_source_names_follow_midi_in() -> None:
    assert sourceName(0xBF, 13) == "ch16ctrl13"
    assert sourceName(0x99, 37) == "ch10n37"
    assert sourceName(0x89, 37) == "ch10n37"
    assert sourceName(0xE0, 0) == "ch1pitch"
    assert sourceName(0xD0, 0) is None


@pytest.mark.parametrize("line, message", [
    (["k1", "knob", "1", "1", "ch1ctrl1", "1"], "kind 'knob'"),
    (["k1", "encoder", "1", "1", "cc1", "1"], "source 'cc1'"),
    (["k1", "encoder", "top", "1", "ch1ctrl1", "1"], "not numbers"),
    (["k[1-2]", "encoder", "1", "[1-3]", "ch1ctrl[1-2]", "-"], "ranges differ"),
    (["k[1-2]", "encoder", "1", "[1-2]", "ch1ctrl1", "-"], "sources listed twice"),
    (["k1", "encoder", "1", "1", "ch1ctrl1", "1", *["-"] * 8, "extra"], "more than 14 cells"),
    (["k1", "encoder", "1", "1", "ch1ctrl1", "1", *["-"] * 7, "relative"], "encoding 'relative'"),
    (["s1", "fader", "1", "1", "ch1ctrl1", "1", *["-"] * 7, "offset"], "encoding 'offset': an encoder's"),
    (["k1", "encoder", "1", "1", "ch1ctrl1", "1", "-", "-", "-", "-", "-", "wide"], "not numbers"),
    (["k1", "encoder", "1", "1", "-", "1"], "source '-'"),
    (["screen", "display", "1", "1", "ch1ctrl1", "-"], "source 'ch1ctrl1'"),
    (["k1", "encoder", "1", "1", "ch1ctrl1", "1", "wide"], "not numbers"),
])
def test_bad_profile_lines_raise(line: list[str], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        parseProfile([PROFILE, line])


def test_the_profile_lays_out_the_map() -> None:
    profile = parseProfile(table(MIDIMAP / "devices" / "lcxl3" / "profile.tsv"))
    named = {control.name: control for control in profile}
    assert named["s1"] == Control("s1", "fader", 4, 3, "ch16ctrl5", 5, 1, 4)
    assert named["pageup"] == Control("pageup", "button", 2, 1, "ch1ctrl106", 106, 1, 1, "page", "Page", "chevron-up",
                                       defaults=((1, "page.previous"), (SHIFTED, "page.first")))
    assert named["mute"] == Control("mute", "button", 9, 1, "ch1ctrl66", 66, 1, 1, "row9", "Mute / Select")
    assert named["trackleft"] == Control("trackleft", "button", 3, 1, "ch1ctrl103", 103, 1, 1, "track", "Track",
                                         "chevron-left", defaults=((SHIFTED, "layer.previous"),))
    assert named["gap"] == Control("gap", "space", 9, 2, "", None, 1, 1, "row9", size=40)
    assert named["mode"] == Control("mode", "fixed", 7, 1, "", None, 2, 1, "shift", "Mode")
    assert named["novation"].size == 40
    assert (named["record"].icon, named["play"].icon) == ("circle", "play")
    assert [control.name for control in profile if control.kind in FIXED] == ["gap", "display", "mode"]
    assert bindable(profile) == lcxl3()


def test_a_profile_without_layout_columns_is_valid() -> None:
    controls = parseProfile([PROFILE[:6], ["k1", "encoder", "1", "3", "ch1ctrl1", "1"]])
    assert controls == [Control("k1", "encoder", 1, 3, "ch1ctrl1", 1, 1, 1, "", "", "")]


def test_profile_header_is_checked() -> None:
    with pytest.raises(ValueError, match="header"):
        parseProfile([["control", "kind"]])


def test_map_rows_parse_with_defaults() -> None:
    rows = parseMap([MAP, ["k1", "noise1:Amp"], [],
                     ["k2", "geo1:Size", "2", "range", "0.1", "0.6", "Quadratic.In", "Size", "ff8000"],
                     ["b1", "geo1:Flash", "-", "pulse"], ["pagedown", "page.next"], ["k3", "geo1:Tx", "", "", "-1"]])
    assert rows == [Row("k1", "noise1:Amp"), Row("k2", "geo1:Size", 2, "range", 0.1, 0.6, "Quadratic.In", "Size", "ff8000"),
                    Row("b1", "geo1:Flash", mode="pulse"), Row("pagedown", "page.next"), Row("k3", "geo1:Tx", low=-1.0)]


def test_map_cells_round_trip_without_trailing_defaults() -> None:
    rows = [Row("k1", "noise1:Amp"), Row("k2", "geo1:Size", 2, None, 0.1, 0.6), Row("b1", "geo1:Flash", color="00ff00"),
            Row("k3", "geo1:Tx", group="geo1")]
    cells = toCells(rows)
    assert cells == [MAP, ["k1", "noise1:Amp"], ["k2", "geo1:Size", "2", "-", "0.1", "0.6"],
                     ["b1", "geo1:Flash", "-", "-", "-", "-", "-", "-", "00ff00"],
                     ["k3", "geo1:Tx", "-", "-", "-", "-", "-", "-", "-", "geo1"]]
    assert parseMap(cells) == rows


def test_a_map_header_may_lack_its_last_columns() -> None:
    assert parseMap([MAP[:9], ["k1", "noise1:Amp"]]) == [Row("k1", "noise1:Amp")]
    for header in ([], ["control"], ["control", "page"], [*MAP, "extra"]):
        with pytest.raises(ValueError, match="header"):
            parseMap([header, ["k1", "noise1:Amp"]])


def test_rows_and_their_groups_follow_a_renamed_owner() -> None:
    rows = [Row("k1", "geo1:Tx", group="geo1"), Row("k2", "geo1:Ty", group="mine"), Row("k3", "noise1:Amp")]
    moved = {"geo1:Tx": "box/geo2:Tx", "geo1:Ty": "box/geo2:Ty", "noise1:Amp": "noise1:Gain"}
    assert renamed(rows, moved) == [Row("k1", "box/geo2:Tx", group="box/geo2"), Row("k2", "box/geo2:Ty", group="mine"),
                                    Row("k3", "noise1:Gain")]


@pytest.mark.parametrize("line, message", [
    (["k1"], "needs a control and a target"),
    (["k1", "Size"], "neither a parameter"),
    (["k1", "a:X", "0"], "page '0'"),
    (["k1", "a:X", "-", "fader"], "mode 'fader'"),
    (["k1", "a:X", "-", "-", "low"], "not numbers"),
    (["k1", "a:X", "-", "-", "-", "-", "Cubic"], "curve 'Cubic'"),
    (["k1", "a:X", "-", "-", "-", "-", "-", "-", "orange"], "color 'orange'"),
])
def test_bad_map_lines_raise(line: list[str], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        parseMap([MAP, line])
