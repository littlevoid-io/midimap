"""QR code image of a text, encoded by the OpenCV that ships with TouchDesigner."""
from __future__ import annotations

from importlib import import_module

import numpy as np

# The OpenCV of TouchDesigner ships without type stubs: imported by name, so the type checkers do not look for
# its classes.
cv2 = import_module("cv2")

# Modules of quiet zone the encoder adds around the code.
ENCODER_QUIET = 2


def qrImage(text: str, size: int) -> np.ndarray:
    """RGBA image (uint8) of the QR code of `text`: black modules on white, without quiet zone (the panel around it
    gives it), a whole number of pixels per module, at most `size` x `size`. Rows run from the bottom, in one
    contiguous block: `copyNumpyArray` reads the memory of the array as it lies, so a flipped view of an array is not
    safe to pass. Transparent, `size` x `size`, while `text` is empty."""
    if not text:
        return np.zeros((size, size, 4), np.uint8)
    modules = cv2.QRCodeEncoder.create().encode(text)[ENCODER_QUIET:-ENCODER_QUIET, ENCODER_QUIET:-ENCODER_QUIET]
    scale = size // modules.shape[0]
    pixels = np.kron(modules, np.ones((scale, scale), np.uint8))
    image = np.full((*pixels.shape, 4), 255, np.uint8)
    image[..., :3] = pixels[..., None]
    return np.ascontiguousarray(image[::-1])
