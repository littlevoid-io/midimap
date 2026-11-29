from __future__ import annotations

from midimap.td.base.extension import requireExtension
from midimap.td.midimap import MidimapExt
from midimap.td.panel.panel import PanelExt


def onProjectPreSave() -> None:
    """The project is about to be saved: the current preset or the live state is written, the pages get the note
    (`docs/dev/touchdesigner-host.md#project-save`); the place of the panel window goes to its pars."""
    requireExtension(parent.Midimap, MidimapExt).Save()
    requireExtension(parent.Midimap.opex("panel"), PanelExt).View.store()


def onExit() -> None:
    """TouchDesigner quits (`PanelExt.Exit`)."""
    requireExtension(parent.Midimap.opex("panel"), PanelExt).Exit()
