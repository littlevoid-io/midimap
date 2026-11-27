"""Loaded by pytest before the mapper tests: stubs the package root `littlelib`, whose init needs TouchDesigner, so
`littlelib.midi.mapper` imports standalone, also when one test file runs alone. The TD global `project` for every
test (`project`)."""
from __future__ import annotations

import sys
import types
from pathlib import Path

import pytest  # type: ignore[import-not-found]

import __main__

LITTLELIB = Path(__file__).parents[3]

package = types.ModuleType("littlelib")
package.__path__ = [str(LITTLELIB)]
sys.modules.setdefault("littlelib", package)


@pytest.fixture(autouse=True)
def project(monkeypatch: pytest.MonkeyPatch) -> None:
    """`project.folder` is the folder holding `modules/littlelib` (`td.project` reads `__main__`)."""
    monkeypatch.setattr(__main__, "project", types.SimpleNamespace(folder=str(LITTLELIB.parents[1])), raising=False)
