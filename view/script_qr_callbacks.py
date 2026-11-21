from __future__ import annotations

from littlelib.midi.surface.view.qr import qrImage

SIZE = 512


def onCook(scriptOp: scriptTOP) -> None:
    """`script_qr` cooks: the QR code of `Mapurl` of the surface. It cooks again when `Mapurl` changes, and only while
    something shows it."""
    scriptOp.copyNumpyArray(qrImage(parent.Surface.par.Mapurl.eval(), SIZE))
