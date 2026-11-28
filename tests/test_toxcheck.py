"""The rules of `tools/toxcheck.py` on expanded tox text; the expansion itself needs `toeexpand` (local only)."""
from __future__ import annotations

from tools.toxcheck import (
    keyProblems,
    listed,
    parLines,
    pathProblems,
    problems,
    stampProblems,
)

TOP = "?\nVersion 67109184 0.1.0\nBuild 67109184 source\nStatus 67109184 reconnecting\n?\n"
SECRET = "zzsynthetic999"


def test_listed_drops_the_header() -> None:
    assert listed("# 4 0 0 0 1\n.build\nmidimap.parm\n\n") == [".build", "midimap.parm"]


def test_par_lines_keep_value_and_expression() -> None:
    pars = parLines('?\nPanelurl 201327057 "" "me.par.Panelkey"\nPage 67108928 1\n?\n')
    assert pars == {"Panelurl": '"" "me.par.Panelkey"', "Page": "1"}


def test_empty_or_absent_key_passes() -> None:
    assert keyProblems({"midimap.parm": TOP}) == []
    assert keyProblems({"midimap.parm": 'Panelkey 67108928 ""\n'}) == []


def test_set_key_is_reported_without_its_value() -> None:
    found = keyProblems({"midimap.parm": f"Panelkey 67108928 {SECRET}\n", "a.text": f"Panelkey 1 {SECRET}\n"})
    assert found == ["midimap.parm: Panelkey is set"]
    assert SECRET not in "".join(found)


def test_key_expression_is_reported() -> None:
    assert keyProblems({"midimap.parm": 'Panelkey 201326673 "" "op(\'key\').text"\n'}) == ["midimap.parm: Panelkey is set"]


def test_absolute_paths_are_reported_by_line_and_par() -> None:
    files = {
        "midimap.parm": 'Page 1 1\nMapfile 67108928 "C:/Work/presets/a.tsv"\n',
        "midimap/a.text": "x = 1\npath = 'D:\\\\data'\n",
        "panel/b.text": "/Users/someone/x\n/home/someone/y\n",
        "midimap.vfs": "x\x00C:\\y\n",
    }
    assert pathProblems(files) == [
        "midimap.parm line 2 (Mapfile): absolute path",
        "midimap/a.text line 2: absolute path",
        "panel/b.text line 1: absolute path",
        "panel/b.text line 2: absolute path",
    ]


def test_urls_and_relative_paths_pass() -> None:
    text = "url = 'https://example.com/a'\nMapfile 1 presets/_working.map.tsv\nx = a?b:c\n"
    assert pathProblems({"midimap.parm": text}) == []


def test_stamp_of_the_source_passes() -> None:
    assert stampProblems(TOP, "0.1.0") == []


def test_stamp_of_an_export_or_another_version_fails() -> None:
    parm = "Version 67109184 0.0.9\nBuild 67109184 abc1234+dirty\n"
    assert stampProblems(parm, "0.1.0") == ["Version is 0.0.9, expected 0.1.0", "Build is abc1234+dirty, expected source"]


def test_missing_stamp_fails() -> None:
    assert stampProblems("?\n?\n", "0.1.0") == ["Version is missing", "Build is missing"]


def test_stamp_is_checked_on_the_top_comp_of_midimap_tox_only() -> None:
    files = {"midimap.parm": TOP, "midimap/panel.parm": "Version 1 0.0.1\n"}
    assert problems("midimap.tox", files, "0.1.0") == []
    assert problems("midimap.tox", {"other.parm": "?\n"}, "0.1.0") == ["Version is missing", "Build is missing"]
    assert problems("panel.tox", {"panel.parm": "?\n"}, "0.1.0") == []
