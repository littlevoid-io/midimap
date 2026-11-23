"""The resting text of a device display (`docs/device.md`): the current preset, the page and its note. The name and
value of a control on touch or change are the device's own temporary texts; they time out on the device."""
from __future__ import annotations

from littlelib.midi.surface.core.automap import Group
from littlelib.midi.surface.core.pages import pageCount, pageNote
from littlelib.midi.surface.core.rows import Row

# The label of the live state: the preset line without a current preset, also in the menu `Preset` and in notes.
LIVE = "Live"
# Title, name and value field of the display.
Lines = tuple[str, str, str]


def titleLines(preset: str, manual: list[Row], groups: list[Group], page: int) -> Lines:
    """The preset (empty: `LIVE`), `Page <page> / <pages>` and the page note. The page count includes the page shown,
    which can be the draft page after the last one."""
    pages = max(pageCount(manual + [row for group in groups for row in group.rows]), page)
    return preset or LIVE, f"Page {page} / {pages}", pageNote(manual, groups, page)
