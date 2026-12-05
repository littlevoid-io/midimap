"""The release tools without TouchDesigner: the version bump (`tools/bump.py`) and the check of the export's stamp
(`tools/exporttox.py`)."""
from __future__ import annotations

from datetime import date

import pytest

from tools.bump import dated, ranged, versioned
from tools.exporttox import unexpected

STAMP = "Build is abc1234, expected source"


def test_the_version_line_is_rewritten() -> None:
    assert versioned('"""Doc."""\n\nVERSION = "0.1.0"\n', "0.2.0") == '"""Doc."""\n\nVERSION = "0.2.0"\n'
    with pytest.raises(ValueError, match="VERSION"):
        versioned("x = 1\n", "0.2.0")


def test_the_unreleased_heading_gets_the_version_and_the_date() -> None:
    text = "# Changelog\n\n## 0.1.0 (unreleased)\n\n- a\n\n## 0.0.9 (2026-01-01)\n"
    assert dated(text, "0.1.1", date(2026, 11, 28)).splitlines()[2] == "## 0.1.1 (2026-11-28)"
    with pytest.raises(ValueError, match="unreleased"):
        dated("# Changelog\n\n## 0.1.0 (2026-01-01)\n", "0.1.1", date(2026, 11, 28))


def test_the_range_of_the_package_follows_the_version() -> None:
    text = '{\n  "dependencies": {\n    "@littlevoid/midimap": "^0.1.0",\n    "lil-gui": "^0.21.0"\n  }\n}\n'
    assert ranged(text, "1.0.0") == text.replace("^0.1.0", "^1.0.0")
    with pytest.raises(ValueError, match="caret range"):
        ranged('{"node_modules/@littlevoid/midimap": {"link": true}}', "1.0.0")


def test_an_export_passes_with_the_stamp_of_the_commit_only() -> None:
    assert unexpected([STAMP], "abc1234") == []
    dirty = "Build is abc1234+dirty, expected source"
    assert unexpected([dirty], "abc1234") == [dirty, f"no '{STAMP}'"]
    assert unexpected(["Panelkey is set", STAMP], "abc1234") == ["Panelkey is set"]
