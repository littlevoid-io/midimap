from __future__ import annotations

from littlelib.midi.mapper.panel.qr import qrImage

SIZE = 512


def onCook(scriptOp: scriptTOP) -> None:
    """`script_qr` cooks: the QR code of `Panelurl` of the mapper. It cooks again when `Panelurl` changes, and only while
    something shows it."""
    scriptOp.copyNumpyArray(qrImage(parent.Mapper.par.Panelurl.eval(), SIZE))
