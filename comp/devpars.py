"""Page `Dev` of the `mapper` COMP: pars for work on the mapper itself, not part of the exported tox: the export of
`midimap.tox` (`export/build.py`) and the rebuild of the panel page."""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import littlelib.midi.mapper.base.td as td
from littlelib.midi.mapper.base.params import requirePar, sortPage
from littlelib.midi.mapper.comp.help import HELP

if TYPE_CHECKING:
    from littlelib.midi.mapper.base.params import ParamManager

DEV_PAGE = "Dev"
# The pars of page `Dev` in order; the export destroys them and the page on its copy (`dropDev`).
DEVELOPMENT = ("Exporttox", "Exportpath", "Rebuildpanel")
# The default file of the export: `dist` in the folder of the tox of the mapper (git-ignored), shown relative to the
# project folder.
EXPORT_PATH = "tdu.collapsePath(me.fileFolder + '/dist/midimap.tox')"


def buildDev(params: ParamManager) -> None:
    """Page `Dev`: the export and its file (`EXPORT_PATH`), then the rebuild of the panel under a separator."""
    page = params.ensurePage(DEV_PAGE, setToCurrent=False)
    ensure = params.ensureParameter
    ensure(page, "Exporttox", "Pulse", label="Export Tox", help=HELP["Exporttox"])
    ensure(page, "Exportpath", "FileSave", defaultExpr=EXPORT_PATH, label="Export Path", help=HELP["Exportpath"])
    ensure(page, "Rebuildpanel", "Pulse", label="Rebuild Panel", startSection=True, help=HELP["Rebuildpanel"])
    sortPage(page, *DEVELOPMENT)


def exportPath(comp: COMP) -> Path:
    """The file `Exportpath` names: absolute, or relative to the project folder."""
    path = str(requirePar(comp, "Exportpath").eval())
    if not path:
        raise ValueError("Exportpath is empty")
    return Path(td.project.folder, path)


def dropDev(comp: COMP) -> None:
    """Destroys the pars of page `Dev` and the page (on the copy of the export); raises when it holds other pars."""
    for name in DEVELOPMENT:
        requirePar(comp, name).destroy()
    page = next(page for page in comp.customPages if page.name == DEV_PAGE)
    if page.pars:
        raise RuntimeError(f"page {DEV_PAGE} holds pars that are not in DEVELOPMENT: {[par.name for par in page.pars]}")
    page.destroy()
