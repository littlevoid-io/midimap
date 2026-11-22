"""The controls a restore would change, for the `Restore default` button of the screen map: judged by the plans of
the restore itself (`Edits.restore`)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.surface.view.sorts import alters

if TYPE_CHECKING:
    from littlelib.midi.surface.surface import SurfaceExt


def restorable(surface: SurfaceExt) -> list[str]:
    """The controls with a default binding (profile) whose restore would change a row, in profile order."""
    defaulted = [control.name for control in surface.Map.controls if control.default]
    return [name for name in defaulted if alters(surface.Edits.restore([name]))]
