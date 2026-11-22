"""Rebuild of the page of the screen map, for work on `web`: `npm run build` writes `view/view.html` again, then the
browser of `webrender` is started again (its cache lives in that process) and loads the new file."""
from __future__ import annotations

import shutil
import subprocess
from collections.abc import Callable
from logging import Logger
from pathlib import Path

import littlelib.td as td
from littlelib.midi.surface.core.protocol import ToPage

WEB = Path(__file__).resolve().parent.parent / "web"
# Frames between two looks at the build, and from the written file to the restart (`text_page` reads it first).
WAIT = 15
SETTLE = 2
# Windows: no console window for the build.
HIDDEN = getattr(subprocess, "CREATE_NO_WINDOW", 0)


class Rebuild:
    def __init__(self, ownerComp: COMP, logger: Logger, send: Callable[[ToPage], None]):
        """`send`: tells the pages that a build runs, and that it failed (a build that worked loads the page again)."""
        self._comp = ownerComp
        self._logger = logger
        self._send = send
        self._process: subprocess.Popen[str] | None = None

    def start(self) -> None:
        """Starts the build, unless one runs. Raises FileNotFoundError without Node."""
        if self._process is not None:
            return
        npm = shutil.which("npm")
        if npm is None:
            raise FileNotFoundError("npm is not on the PATH: the page is built with Node")
        self._logger.info("Building the page of the screen map")
        self._process = subprocess.Popen([npm, "run", "build"], cwd=WEB, text=True, stdout=subprocess.PIPE,
                                         stderr=subprocess.STDOUT, creationflags=HIDDEN)
        self._send({"type": "building", "running": True})
        td.run("args[0].check()", self, delayFrames=WAIT)

    def check(self) -> None:
        """Looks at the build: still running, failed (its output is logged), or done (the browser starts again)."""
        process = self._process
        if process is None:
            return
        if process.poll() is None:
            td.run("args[0].check()", self, delayFrames=WAIT)
            return
        self._process = None
        output = process.communicate()[0]
        if process.returncode:
            self._logger.error("The build of the page failed:\n%s", output)
            self._send({"type": "building", "running": False})
            return
        td.run("args[0].restart()", self, delayFrames=SETTLE)

    def restart(self) -> None:
        browser = self._comp.opex("webrender").asType(td.webrenderTOP)
        browser.par.autorestartpulse.pulse()
        browser.par.reloadsrc.pulse()
        self._logger.info("The page of the screen map is rebuilt")
