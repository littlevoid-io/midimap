from __future__ import annotations

from littlelib.midi.mapper.mapper import MapperExt
from littlelib.midi.mapper.panel.panel import PanelExt
from littlelib.utils.extensions.extensions import requireExtension


def onProjectPreSave() -> None:
    """The project is about to be saved: the current preset or the live state is written, the pages get the note
    (`docs/saving.md`); the place of the panel window goes to its pars."""
    requireExtension(parent.Mapper, MapperExt).Save()
    requireExtension(parent.Mapper.opex("panel"), PanelExt).View.store()
