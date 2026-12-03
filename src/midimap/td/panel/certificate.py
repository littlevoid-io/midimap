"""The TLS certificate of the panel server (`Panelsecure`): a key and a self-signed certificate for the addresses of
this machine in `web/certificate` (not in git), made by `npm run certificate` (`web/build/certificate.ts`) in a worker
thread when they are missing. `webserver` serves TLS and the addresses say https once `PanelExt.Secure` is set: with
`Panelsecure` on and the files there. Without them the panel stays on http. The browser of `webrender` does not know
the certificate: it runs with `--ignore-certificate-errors` (its `options`) while `Secure` is set."""
from __future__ import annotations

import shutil
import subprocess
from collections.abc import Callable
from logging import Logger

from midimap.td.base.threads import getThreadManager
from midimap.td.panel.rebuild import NO_NODE, OPTIONS, WEB

FOLDER = WEB / "certificate"
NO_WEB = "No web folder beside midimap: the certificate of HTTPS is made there. The panel stays on http."


class Certificate:
    """`wanted`: `Panelsecure` of the `midimap` COMP; `write(secure)` sets `Secure` of `PanelExt`."""

    def __init__(self, logger: Logger, wanted: Callable[[], bool], write: Callable[[bool], None]):
        self._logger, self._wanted, self._write = logger, wanted, write
        self._running = False
        # Read by `webserver` (`privatekey`, `certificate`).
        self.keyFile = (FOLDER / "panel.key").as_posix()
        self.certificateFile = (FOLDER / "panel.crt").as_posix()

    def made(self) -> bool:
        return all((FOLDER / name).is_file() for name in ("panel.key", "panel.crt"))

    def apply(self) -> None:
        """The start, or `Panelsecure` changed: `Secure` follows it once the files are there; missing, they are made
        first."""
        secure = self._wanted()
        if not secure or self.made():
            self._write(secure)
        elif not self._running:
            self._make()

    def _make(self) -> None:
        npm = shutil.which("npm")
        if not WEB.is_dir() or npm is None:
            self._logger.error(NO_NODE if WEB.is_dir() else NO_WEB)
            return
        self._logger.info("Making the certificate of the panel")
        self._running = True
        manager = getThreadManager()
        task = manager.TDTask(target=subprocess.run, args=([npm, "run", "certificate"],), kwargs=OPTIONS,
                              SuccessHook=self._made, ExceptHook=self._broken)
        manager.EnqueueTask(task)

    def _made(self) -> None:
        self._running = False
        self._write(self._wanted() and self.made())

    def _broken(self, exception: tuple | None) -> None:
        self._running = False
        error = exception[1] if exception else None
        self._logger.error("The certificate of the panel could not be made:\n%s",
                           getattr(error, "output", None) or error)
