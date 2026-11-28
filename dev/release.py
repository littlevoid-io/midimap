"""Callbacks of `execute_release` in `release.toe`. Started by `tools/exporttox.py` (`MIDIMAP_RELEASE` set): loads
`midimap.tox` from `MIDIMAP_SOURCE` with the device and the panel off, exports it (`td/export/build.py`), writes the
outcome to `MIDIMAP_RESULT` and quits. Opened by hand, the toe does nothing."""
import os
import sys
import traceback
from pathlib import Path

# Frames between the load and the export: the extensions and the tables are there.
SETTLE = 30


def onStart():
    if not os.environ.get("MIDIMAP_RELEASE"):
        return
    try:
        begin(Path(os.environ["MIDIMAP_SOURCE"]))
    except Exception:
        finish("error\n" + traceback.format_exc())


def begin(source):
    sys.path.insert(0, str(source))
    comp = parent().create(baseCOMP, "midimap")
    comp.par.externaltox = str(source / "midimap" / "midimap.tox")
    comp.par.reinitnet.pulse()
    # Off in the frame of the load: no port opens, no page is served.
    comp.par.Active = False
    comp.par.Panelactive = False
    run("args[0](args[1])", export, comp, delayFrames=SETTLE)


def export(comp):
    try:
        from midimap.td.comp.devpars import exportPath
        from midimap.td.export.build import export as build

        finish(f"ok\n{build(comp, exportPath(comp))}")
    except Exception:
        finish("error\n" + traceback.format_exc())


def finish(text):
    Path(os.environ["MIDIMAP_RESULT"]).write_text(text, encoding="utf-8")
    project.quit(force=True)
