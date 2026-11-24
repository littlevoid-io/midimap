"""The controls a restore would change, for the `Restore default` button of the panel: judged by the plans of
the restore itself (`Edits.restore`)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.mapper.panel.sorts import alters

if TYPE_CHECKING:
    from littlelib.midi.mapper.mapper import MapperExt


def restorable(mapper: MapperExt) -> list[str]:
    """The controls with a default binding (profile) on the layer shown whose restore would change a row, in profile
    order."""
    layer = mapper.Map.layer()
    defaulted = [control.name for control in mapper.Map.controls if layer in dict(control.defaults)]
    return [name for name in defaulted if alters(mapper.Edits.restore([name]))]
