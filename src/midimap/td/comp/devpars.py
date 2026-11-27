"""Page `Dev` of the `midimap` COMP: the version and the build, then the pars for work on midimap itself, which the
exported tox leaves out: the export of `midimap.tox` (`export/build.py`) and the rebuild of the panel page."""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import midimap.td.base.td as td
from midimap.td.base.params import requirePar, setIfChanged, sortPage
from midimap.td.comp.help import HELP
from midimap.version import VERSION

if TYPE_CHECKING:
    from midimap.td.base.params import ParamManager

DEV_PAGE = "Dev"
# Read-only, also in the exported tox: the version of the code that runs (`stampVersion`), the version the COMP was
# saved with while it differs, and where the COMP comes from: `SOURCE`, or the git commit an export was made from
# (`stampBuild`).
INFO = ("Version", "Versionnote", "Build")
SOURCE = "source"
# For work on midimap; the export destroys them on its copy (`dropTools`).
TOOLS = ("Exporttox", "Exportpath", "Rebuildpanel")
# The pars of page `Dev` in order.
DEVELOPMENT = INFO + TOOLS
# The default file of the export: `dist` in the folder of `midimap.tox` (git-ignored), shown relative to the
# project folder.
EXPORT_PATH = "tdu.collapsePath(me.fileFolder + '/dist/midimap.tox')"


def buildInfo(params: ParamManager) -> Page:
    """Page `Dev` with `INFO` first; returns the page."""
    page = params.ensurePage(DEV_PAGE, setToCurrent=False)
    params.ensureParameter(page, "Version", "String", "", readOnly=True, help=HELP["Version"])
    params.ensureParameter(page, "Versionnote", "String", "", label="Version Note", readOnly=True,
                           help=HELP["Versionnote"])
    params.ensureParameter(page, "Build", "String", SOURCE, readOnly=True, help=HELP["Build"])
    sortPage(page, *INFO)
    return page


def buildDev(params: ParamManager) -> None:
    """Page `Dev`: the version and the build, the export and its file (`EXPORT_PATH`) under a separator, then the
    rebuild of the panel under another."""
    page = buildInfo(params)
    ensure = params.ensureParameter
    ensure(page, "Exporttox", "Pulse", label="Export Tox", startSection=True, help=HELP["Exporttox"])
    ensure(page, "Exportpath", "FileSave", defaultExpr=EXPORT_PATH, label="Export Path", help=HELP["Exportpath"])
    ensure(page, "Rebuildpanel", "Pulse", label="Rebuild Panel", startSection=True, help=HELP["Rebuildpanel"])
    sortPage(page, *DEVELOPMENT)


def stampVersion(params: ParamManager) -> str:
    """Writes the version of the running code to `Version` (made when missing, with `INFO`) and `versionNote` to
    `Versionnote`; returns the version the COMP held before: empty, or that of the code it was saved with."""
    buildInfo(params)
    par = requirePar(params.ownerComp, "Version")
    before = str(par.eval())
    setIfChanged(par, "val", VERSION)
    setIfChanged(requirePar(params.ownerComp, "Versionnote"), "val", versionNote(before))
    return before


def versionNote(saved: str) -> str:
    """The note of a COMP saved with the version `saved`: empty for the running one or none."""
    return "" if saved in ("", VERSION) else f"saved with {saved}, code is {VERSION}"


def stampBuild(comp: COMP, build: str) -> None:
    """`Version` and `Build` of the copy of an export: the running version and the commit it is made from."""
    requirePar(comp, "Version").val = VERSION
    requirePar(comp, "Build").val = build


def exportPath(comp: COMP) -> Path:
    """The file `Exportpath` names: absolute, or relative to the project folder."""
    path = str(requirePar(comp, "Exportpath").eval())
    if not path:
        raise ValueError("Exportpath is empty")
    return Path(td.project.folder, path)


def dropTools(comp: COMP) -> None:
    """Destroys `TOOLS` (on the copy of the export); raises when page `Dev` then holds other pars than `INFO`."""
    for name in TOOLS:
        requirePar(comp, name).destroy()
    page = next(page for page in comp.customPages if page.name == DEV_PAGE)
    left = [par.name for par in page.pars if par.name not in INFO]
    if left:
        raise RuntimeError(f"page {DEV_PAGE} holds pars that are not in DEVELOPMENT: {left}")
