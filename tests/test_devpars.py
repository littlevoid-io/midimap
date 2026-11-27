"""Page `Dev` of the mapper (`comp/devpars.py`), built on the stand-in of `ParamManager` (`test_pars.py`): the
version and the build, the export, its file relative to the project folder (`conftest.py`), the rebuild of the panel;
the commit of an export (`export/revision.py`)."""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

from midimap.comp.devpars import DEVELOPMENT, INFO, TOOLS
from midimap.export.revision import revision

from .test_pars import builtPages


def test_the_dev_page_holds_the_version_the_export_and_the_rebuild_under_separators() -> None:
    params = builtPages()
    assert DEVELOPMENT == ("Version", "Build", "Exporttox", "Exportpath", "Rebuildpanel")
    assert params.pages["Dev"].made == list(DEVELOPMENT)
    assert params.pages["Dev"].sorted == DEVELOPMENT
    assert {name: params.made[name][0] for name in TOOLS} == {"Exporttox": "Pulse", "Exportpath": "FileSave",
                                                                    "Rebuildpanel": "Pulse"}
    labels = {name: params.made[name][1]["label"] for name in TOOLS}
    assert labels == {"Exporttox": "Export Tox", "Exportpath": "Export Path", "Rebuildpanel": "Rebuild Panel"}
    assert params.made["Exporttox"][1]["startSection"] is True
    assert params.made["Rebuildpanel"][1]["startSection"] is True
    assert params.made["Exportpath"][1]["defaultExpr"] == "tdu.collapsePath(me.fileFolder + '/dist/midimap.tox')"


def test_version_and_build_are_read_only_strings() -> None:
    params = builtPages()
    assert {name: params.made[name][0] for name in INFO} == {"Version": "String", "Build": "String"}
    assert all(params.made[name][1]["readOnly"] is True for name in INFO)


@pytest.mark.skipif(sys.platform == "emscripten", reason="Pyodide starts no process")
def test_the_revision_is_the_short_commit_of_the_repo_marked_when_files_are_changed() -> None:
    assert re.fullmatch(r"[0-9a-f]{7,}(\+dirty)?", revision(Path(__file__).parent))
