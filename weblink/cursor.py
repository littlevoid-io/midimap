"""The cursor of a page shown on a Panel COMP: CSS cursor names mapped to the menu of the COMP's `cursor` par."""
from __future__ import annotations

from collections.abc import Callable

from littlelib.midi.mapper.base.params import setIfChanged

# The arrow of TouchDesigner (Normal Select): CSS names without an entry show it.
ARROW = "pointer"
# CSS cursor -> menu name of the Panel COMP par `cursor` (menu read from TouchDesigner 2025.33230).
CURSORS = {
    "default": ARROW,
    "pointer": "linkselect",
    "grab": "linkselect",
    "grabbing": "linkselect",
    "text": "ibeam",
    "vertical-text": "ibeam",
    "crosshair": "cross",
    "cell": "cross",
    "wait": "busy",
    "progress": "busy",
    "none": "invisible",
    "move": "arrowAll",
    "all-scroll": "arrowAll",
    "ns-resize": "arrowUpDown",
    "row-resize": "arrowUpDown",
    "ew-resize": "arrowLeftRight",
    "col-resize": "arrowLeftRight",
}


def cursorOf(css: str) -> str:
    """The menu name of `cursor` for the CSS cursor `css`."""
    return CURSORS.get(css, ARROW)


class PanelCursor:
    """The cursor of the page over `panel`: the page's cursor while the pointer is inside, the arrow outside, so a tox
    save stores the arrow."""

    def __init__(self, panel: Callable[[], COMP]):
        self._panel = panel
        self._wanted = "default"
        self.over = False

    def want(self, css: str) -> None:
        """The page shows the CSS cursor `css`."""
        self._wanted = css
        self._show()

    def inside(self, over: bool) -> None:
        """The pointer is over the panel, or left it."""
        self.over = over
        self._show()

    def reset(self) -> None:
        """The page is gone: the arrow."""
        self.want("default")

    def _show(self) -> None:
        setIfChanged(self._panel().par.cursor, "val", cursorOf(self._wanted) if self.over else ARROW)
