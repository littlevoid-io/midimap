from __future__ import annotations

from midimap.td.panel.qr import qrImage

SIZE = 512


def onCook(scriptOp: scriptTOP) -> None:
    """`script_qr` cooks: the QR code of `Panelurl` of the `midimap` COMP. It cooks again when `Panelurl` changes, and
    only while something shows it."""
    scriptOp.copyNumpyArray(qrImage(parent.Midimap.par.Panelurl.eval(), SIZE))
