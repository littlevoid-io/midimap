from __future__ import annotations

from littlelib.midi.surface.view.view import ViewExt
from littlelib.utils.extensions.extensions import requireExtension


def onTableChange(dat: DAT) -> None:
    """`in_state` or `in_bindings` changed."""
    view = requireExtension(parent.View, ViewExt)
    if dat.name == "in_bindings":
        view.Publish()
    else:
        view.Send()
