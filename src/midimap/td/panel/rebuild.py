"""Rebuild of the page of the panel: `npm run build` writes `panel/panel.html` again, in a worker thread of the
ThreadManager of TouchDesigner, which calls back on the main thread when it ends. Then the browser of `webrender` is
started again (its cache lives in that process) and loads the new file. While the build runs, and after it failed,
new requests get the loading page (`loading.py`)."""
from __future__ import annotations

import shutil
import subprocess
from collections.abc import Callable
from logging import Logger
from pathlib import Path

import midimap.td.base.td as td
from midimap.core.protocol import ToPage
from midimap.td.base.threads import getThreadManager
from midimap.td.panel.loading import Loading

# The repo root: `src/midimap/td/panel` up four folders; `resolve` follows a junction to the repo.
WEB = Path(__file__).resolve().parents[4] / "web"
# Frames from the written file to the restart (`text_page` reads it first).
SETTLE = 2
# Windows: no console window for the build.
HIDDEN = getattr(subprocess, "CREATE_NO_WINDOW", 0)
OPTIONS = {"cwd": WEB, "check": True, "text": True, "stdout": subprocess.PIPE, "stderr": subprocess.STDOUT,
           "creationflags": HIDDEN}
NO_WEB = "No web folder beside midimap: the tox holds the built page, not its sources. Rebuild Panel does nothing."
NO_NODE = "npm is not on the PATH: the page is built with Node."


class Rebuild:
    def __init__(self, ownerComp: COMP, logger: Logger, send: Callable[[ToPage], None]):
        """`send`: tells the pages that a build runs, and that it failed (a build that worked loads the page again)."""
        self._comp = ownerComp
        self._logger = logger
        self._send = send
        self.loading = Loading()

    def requested(self) -> None:
        """`Rebuildpanel`: a page shown in `webrender` stays until the build ends; a failure shown there gives way to
        the loading page. Without the web folder (an exported tox) the page stays: it cannot be built there."""
        if not WEB.is_dir():
            self._logger.warning(NO_WEB)
            return
        shown = bool(self.loading.failure)
        self._start()
        if shown:
            self._reload()

    def _start(self) -> None:
        """Starts the build, unless one runs."""
        if self.loading.running:
            return
        npm = shutil.which("npm")
        if not WEB.is_dir():
            self._failed(NO_WEB)
        elif npm is None:
            self._failed(NO_NODE)
        else:
            self._run(npm)

    def opened(self, built: bool) -> None:
        """The panel opens. Without a `built` page a build starts and `webrender` shows the loading page; with one,
        a failure gives way to the page, and a running build shows the loading page."""
        if not built:
            self._start()
            self._reload()
        elif self.loading.dismiss():
            self._reload()

    def _run(self, npm: str) -> None:
        self._logger.info("Building the page of the panel")
        self.loading.started()
        manager = getThreadManager()
        hooks = {"SuccessHook": self._built, "ExceptHook": self._broken}
        manager.EnqueueTask(manager.TDTask(target=subprocess.run, args=([npm, "run", "build"],), kwargs=OPTIONS,
                                           **hooks))
        self._send({"type": "building", "running": True})

    def _built(self) -> None:
        td.run("args[0].restart()", self, delayFrames=SETTLE)

    def _broken(self, exception: tuple | None) -> None:
        error = exception[1] if exception else None
        self._failed(str(getattr(error, "output", None) or error))

    def _failed(self, output: str) -> None:
        self.loading.ended(output.strip() or "The build failed without output.")
        self._logger.error("The build of the page failed:\n%s", output)
        self._send({"type": "building", "running": False})

    def restart(self) -> None:
        self.loading.ended()
        browser = self._render()
        browser.par.autorestartpulse.pulse()
        browser.par.reloadsrc.pulse()
        self._logger.info("The page of the panel is rebuilt")

    def _reload(self) -> None:
        self._render().par.reloadsrc.pulse()

    def _render(self) -> webrenderTOP:
        return self._comp.opex("webrender").asType(td.webrenderTOP)
