"""Loaded by pytest before the midimap tests: TD globals for every test (`project`); the option `--devices` of
`test_conformance.py`."""
from __future__ import annotations

import types
from pathlib import Path

import pytest  # type: ignore[import-not-found]

import __main__

from .stand_ins import Dependency, ParMode

REPO = Path(__file__).parents[1]


@pytest.fixture(autouse=True)
def project(monkeypatch: pytest.MonkeyPatch) -> None:
    """`project.folder` is the repo root (`td.project` reads `__main__`); `ParMode` and `tdu.Dependency` stand in."""
    monkeypatch.setattr(__main__, "project", types.SimpleNamespace(folder=str(REPO)), raising=False)
    monkeypatch.setattr(__main__, "ParMode", ParMode, raising=False)
    monkeypatch.setattr(__main__, "tdu", types.SimpleNamespace(Dependency=Dependency), raising=False)


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--devices", type=Path, default=None,
                     help="a folder of device folders (a project's `devices`): the conformance tests run on them")
