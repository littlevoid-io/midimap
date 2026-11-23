from __future__ import annotations

from littlelib.midi.surface.surface import SurfaceExt
from littlelib.utils.extensions.extensions import requireExtension


def onProjectPreSave() -> None:
    """The project is about to be saved: the current preset is written (`docs/saving.md`)."""
    requireExtension(parent.Surface, SurfaceExt).Save()
