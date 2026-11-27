"""Page `Dev` of midimap (`comp/devpars.py`), built on the stand-in of `ParamManager` (`test_pars.py`): the
version and the build, the export, its file relative to the project folder (`conftest.py`), the rebuild of the panel;
the commit of an export (`export/revision.py`)."""
from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any, cast

import pytest

from midimap.td.comp.devpars import DEVELOPMENT, INFO, TOOLS, stampVersion, versionNote
from midimap.td.export.revision import revision
from midimap.version import VERSION

from .test_pars import builtPages


def test_the_dev_page_holds_the_version_the_export_and_the_rebuild_under_separators() -> None:
    params = builtPages()
    assert DEVELOPMENT == ("Version", "Versionnote", "Build", "Exporttox", "Exportpath", "Rebuildpanel")
    assert params.pages["Dev"].made == list(DEVELOPMENT)
    assert params.pages["Dev"].sorted == DEVELOPMENT
    assert {name: params.made[name][0] for name in TOOLS} == {"Exporttox": "Pulse", "Exportpath": "FileSave",
                                                                    "Rebuildpanel": "Pulse"}
    labels = {name: params.made[name][1]["label"] for name in TOOLS}
    assert labels == {"Exporttox": "Export Tox", "Exportpath": "Export Path", "Rebuildpanel": "Rebuild Panel"}
    assert params.made["Exporttox"][1]["startSection"] is True
    assert params.made["Rebuildpanel"][1]["startSection"] is True
    assert params.made["Exportpath"][1]["defaultExpr"] == "tdu.collapsePath(me.fileFolder + '/dist/midimap.tox')"


def test_version_its_note_and_build_are_read_only_strings() -> None:
    params = builtPages()
    assert {name: params.made[name][0] for name in INFO} == {"Version": "String", "Versionnote": "String",
                                                            "Build": "String"}
    assert all(params.made[name][1]["readOnly"] is True for name in INFO)


def test_the_note_names_a_version_the_comp_was_saved_with_other_than_the_code() -> None:
    assert (versionNote(""), versionNote(VERSION)) == ("", "")
    assert versionNote("0.0.1") == f"saved with 0.0.1, code is {VERSION}"


def test_the_stamp_writes_the_version_and_the_note_and_returns_the_saved_version() -> None:
    params = builtPages()
    saved = stampVersion(cast("Any", params))
    assert (params.ownerComp.par["Version"].val, params.ownerComp.par["Versionnote"].val) == (VERSION, versionNote(saved))


@pytest.mark.skipif(sys.platform == "emscripten", reason="Pyodide starts no process")
def test_the_revision_is_the_short_commit_of_the_repo_marked_when_files_are_changed() -> None:
    assert re.fullmatch(r"[0-9a-f]{7,}(\+dirty)?", revision(Path(__file__).parent))
