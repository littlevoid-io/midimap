from __future__ import annotations

from littlelib.midi.surface.surface import SurfaceExt
from littlelib.midi.surface.view.view import ViewExt
from littlelib.utils.extensions.extensions import requireExtension


def onProjectPreSave() -> None:
    """The project is about to be saved: the current preset or the live state is written (`docs/saving.md`); the
    screen map gets the state, with the note of the save."""
    requireExtension(parent.Surface, SurfaceExt).Save()
    requireExtension(parent.Surface.opex("view"), ViewExt).Send()
