"""The page the panel serves while its page is built (`rebuild.py`): it reloads itself every second until the built
page is served; after a failed build it shows the output of the build and stays. It is served under the key rule of
the page (`access.py`), holds no key and no address, loads nothing and runs no script."""
from __future__ import annotations

from html import escape
from pathlib import Path
from string import Template

TEMPLATE = Template((Path(__file__).parent / "loading.html").read_text(encoding="utf-8"))
REFRESH = '<meta http-equiv="refresh" content="1">'
# The characters of the build output the page shows at most: the end, where the error is.
TAIL = 4000
BUILDING = {"state": "running", "status": "Building", "title": "Building the panel",
            "text": "The page of the panel is built again (npm run build in midi/mapper/web). It loads once the "
                    "build ends.", "hint": "This takes a few seconds."}
FAILED = {"state": "failed", "status": "Build failed", "title": "The panel could not be built",
          "text": "npm run build in midi/mapper/web failed. Its output:",
          "hint": "Fix the error, then pulse Rebuild Panel (Rebuildpanel) on the mapper COMP. Opening the panel "
                  "again shows the last built page, if there is one."}


def loadingPage(failure: str) -> str:
    """The loading page: building while `failure` is empty, else the failure, the output of the failed build."""
    fields = {**(FAILED if failure else BUILDING), "output": failure[-TAIL:]}
    texts = {name: escape(value) for name, value in fields.items()}
    return TEMPLATE.substitute(texts, refresh="" if failure else REFRESH)


class Loading:
    """Whether the panel serves the loading page: while a build runs, and after one failed until a build starts or
    the panel opens again with a built page."""

    def __init__(self) -> None:
        self.running = False
        # The output of the last failed build; empty: none.
        self.failure = ""

    def started(self) -> None:
        self.running, self.failure = True, ""

    def ended(self, failure: str = "") -> None:
        self.running, self.failure = False, failure

    def page(self) -> str | None:
        """The loading page to serve; None: the built page."""
        return loadingPage(self.failure) if self.running or self.failure else None

    def dismiss(self) -> bool:
        """The panel opens with a built page: a failure gives way to it. True while the loading page was served (a
        build runs, or a failure was shown): the browser must load the page again."""
        shown = self.running or bool(self.failure)
        if not self.running:
            self.failure = ""
        return shown
