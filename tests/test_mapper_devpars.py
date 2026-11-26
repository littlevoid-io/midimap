"""Page `Dev` of the mapper (`comp/devpars.py`), built on the stand-in of `ParamManager` (`test_mapper_pars.py`): the
export, its file relative to the project folder (`conftest.py`), the rebuild of the panel."""
from __future__ import annotations

from littlelib.midi.mapper.comp.devpars import DEVELOPMENT
from test_mapper_pars import builtPages


def test_the_dev_page_holds_the_export_then_the_rebuild_under_a_separator() -> None:
    params = builtPages()
    assert DEVELOPMENT == ("Exporttox", "Exportpath", "Rebuildpanel")
    assert params.pages["Dev"].made == list(DEVELOPMENT)
    assert params.pages["Dev"].sorted == DEVELOPMENT
    assert {name: params.made[name][0] for name in DEVELOPMENT} == {"Exporttox": "Pulse", "Exportpath": "FileSave",
                                                                    "Rebuildpanel": "Pulse"}
    labels = {name: params.made[name][1]["label"] for name in DEVELOPMENT}
    assert labels == {"Exporttox": "Export Tox", "Exportpath": "Export Path", "Rebuildpanel": "Rebuild Panel"}
    assert params.made["Rebuildpanel"][1]["startSection"] is True
    assert params.made["Exportpath"][1]["defaultExpr"] == "tdu.collapsePath(me.fileFolder + '/dist/midimap.tox')"
