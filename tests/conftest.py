"""Loaded by pytest before the midimap tests: the TD global `project` for every test (`project`)."""
from __future__ import annotations

import types
from pathlib import Path

import pytest  # type: ignore[import-not-found]

import __main__

REPO = Path(__file__).parents[3]


@pytest.fixture(autouse=True)
def project(monkeypatch: pytest.MonkeyPatch) -> None:
    """`project.folder` is the folder holding `modules/midimap` (`td.project` reads `__main__`)."""
    monkeypatch.setattr(__main__, "project", types.SimpleNamespace(folder=str(REPO)), raising=False)
