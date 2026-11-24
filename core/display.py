"""The resting text of a device display (`docs/device.md`): the current preset, the page, the layer and the page note.
The name and value of a control on touch or change are the device's own temporary texts; they time out on the
device."""
from __future__ import annotations

from littlelib.midi.mapper.core.automap import Group
from littlelib.midi.mapper.core.pages import pageCount, pageNote
from littlelib.midi.mapper.core.rows import Row

# The label of the live state: the preset line without a current preset, also in the menu `Preset` and in notes.
LIVE = "Live"
# Title, name and value field of the display.
Lines = tuple[str, str, str]


def titleLines(preset: str, rows: list[Row], groups: list[Group], page: int, layer: int = 1,
               shifted: bool = False) -> Lines:
    """The preset (empty: `LIVE`), `Page <page> / <pages>`, and `Layer <n>` (none on layer 1) with the page note. The
    page count includes the page shown, which can be the draft page after the last one."""
    pages = max(pageCount(rows + [row for group in groups for row in group.rows]), page)
    shown = f"Layer {layer}" if layer > 1 else ""
    note = " ".join(part for part in (shown, pageNote(rows, groups, page, layer, shifted)) if part)
    return preset or LIVE, f"Page {page} / {pages}", note
