"""Presets without TouchDesigner: the values file, the capture, differs, names, stepping, renames and the marks. The
vectors (`midi/mapper/spec/vectors`) are shared with the web port."""
from __future__ import annotations

from typing import Any

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.core.actions import actionLabel, presetName
from littlelib.midi.mapper.core.events import State
from littlelib.midi.mapper.core.lights import Light
from littlelib.midi.mapper.core.marks import (
    DRIVEN,
    MISSING,
    changedTargets,
    differs,
    kept,
    lighted,
    missed,
    sameRows,
    warned,
)
from littlelib.midi.mapper.core.names import (
    copyName,
    freeName,
    listed,
    nameNote,
    stepped,
    taken,
)
from littlelib.midi.mapper.core.params import Param, action
from littlelib.midi.mapper.core.presets import (
    captured,
    cellsText,
    formatted,
    parseValues,
    renamedPreset,
    valueCells,
    writes,
)
from littlelib.midi.mapper.core.rows import Row, parseMap
from mapper_helpers import vectors


@pytest.mark.parametrize("case", vectors("presetValues"), ids=lambda case: case["name"])
def test_the_values_file(case: dict[str, Any]) -> None:
    if "formatted" in case:
        assert [formatted(value) for value, _ in case["formatted"]] == [text for _, text in case["formatted"]]
    elif "targets" in case:
        found = captured(case["targets"], case["current"], case["stored"])
        assert list(found.items()) == list(case["values"].items())
    elif case.get("error"):
        with pytest.raises(ValueError):
            parseValues(case["text"])
    else:
        assert parseValues(case["text"]) == case["values"]
        assert cellsText(valueCells(case["values"])) == case["text"]


@pytest.mark.parametrize("case", vectors("presetDiffers"))
def test_values_and_maps_differ(case: dict[str, Any]) -> None:
    if "rows" in case:
        rows, other = ([Row(*cells) for cells in case[key]] for key in ("rows", "other"))
        assert sameRows(rows, other) == case["same"]
        return
    param = Param("a:X", "X", **case["param"])
    assert differs(case["value"], case["stored"], param) == case["differs"]


@pytest.mark.parametrize("case", vectors("presetNames"))
def test_preset_names(case: dict[str, Any]) -> None:
    if "note" in case:
        assert (nameNote(case["note"], case["names"]) == "") == case["valid"]
    elif "free" in case:
        assert freeName(case["free"]) == case["name"]
    elif "copy" in case:
        assert copyName(case["copy"], case["names"]) == case["name"]
    else:
        assert listed(case["files"]) == case["names"]
        assert sorted(taken(case["files"])) == case["taken"]


@pytest.mark.parametrize("case", vectors("presetSteps"))
def test_preset_steps_cycle_by_name(case: dict[str, Any]) -> None:
    assert stepped(case["names"], case["current"], case["step"]) == case["result"]


@pytest.mark.parametrize("case", vectors("presetRenames"), ids=lambda case: case["name"])
def test_renames_reach_both_files_of_a_preset(case: dict[str, Any]) -> None:
    if case.get("error"):
        with pytest.raises(ValueError):
            renamedPreset(case["map"], case["values"], case["pairs"])
        return
    assert list(renamedPreset(case["map"], case["values"], case["pairs"])) == case["result"]


def test_preset_actions_are_map_targets_with_default_labels() -> None:
    rows = parseMap([["control", "target"], ["b1", "preset.intro"], ["b2", "preset.next"], ["b3", "preset.previous"]])
    assert [action(row).label for row in rows] == ["intro", "Next preset", "Previous preset"]
    assert [presetName(row.target) for row in rows] == ["intro", "", ""]
    assert (actionLabel("preset."), presetName("preset.a:X")) == ("", "")
    with pytest.raises(ValueError):
        parseMap([["control", "target"], ["b1", "preset."]])


def test_writes_and_changed_targets() -> None:
    params = {"a:X": Param("a:X", "X", "float"), "a:M": Param("a:M", "M", "menu", 0, 3)}
    assert writes({"a:X": "0.50", "a:M": "2"}) == [("a:X", 0.5), ("a:M", 2.0)]
    current = {"a:X": 0.7, "a:M": 2.0, "a:N": 1.0, "a:S": 1.0}
    assert changedTargets(current, {"a:X": "0.5", "a:M": "2", "a:N": "0"}, params) == {"a:X"}


def test_recall_warnings_clear_when_the_target_is_usable_or_its_rows_change() -> None:
    rows = [Row("k1", "a:X"), Row("k2", "a:Y"), Row("k3", "a:X", 2)]
    misses = missed(["a:X", "a:Y", "a:X", "a:Z"], {"a:Y"}, rows)
    assert [(miss.target, miss.reason, len(miss.rows)) for miss in misses] == [
        ("a:X", MISSING, 2), ("a:Y", DRIVEN, 1), ("a:Z", MISSING, 0)]
    assert warned(misses, [rows[0], rows[1], Row("k1", "a:Y")]) == {"k1": MISSING, "k2": DRIVEN}
    moved = [Row("k4", "a:X"), Row("k3", "a:X", 2), rows[1]]
    assert [miss.target for miss in kept(misses, moved, lambda target: target == "a:Y")] == ["a:Z"]
    assert [miss.target for miss in kept(misses, rows, lambda target: False)] == ["a:X", "a:Y", "a:Z"]


def test_a_preset_button_lights_while_its_preset_is_current() -> None:
    states = [State("b1", "intro", "", None, "ffffff", "", "preset.intro", light=Light("action")),
              State("b2", "Next preset", "", None, "ffffff", "", "preset.next", light=Light("action"))]
    on, other = lighted(states, "intro", True), lighted(states, "outro", False)
    assert (on[0].position, on[0].light, other[0].position) == (1.0, Light("toggle", index=1), 0.0)
    assert on[1] == states[1]
