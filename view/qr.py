"""QR code image of a text, encoded by the OpenCV that ships with TouchDesigner."""
from __future__ import annotations

from importlib import import_module

import numpy as np

# The OpenCV of TouchDesigner ships without type stubs: imported by name, so the type checkers do not look for
# its classes.
cv2 = import_module("cv2")

# Modules of quiet zone around the code: the encoder adds 2, the standard asks for 4.
QUIET = 4
ENCODER_QUIET = 2


def qrImage(text: str, size: int) -> np.ndarray:
    """RGBA image (`size` x `size`, uint8) of the QR code of `text`: black modules on white, a whole number of pixels
    per module, centered. Rows run from the bottom, in one contiguous block: `copyNumpyArray` reads the memory of the
    array as it lies, so a flipped view of an array is not safe to pass. Transparent while `text` is empty."""
    image = np.zeros((size, size, 4), np.uint8)
    if not text:
        return image
    modules = cv2.QRCodeEncoder.create().encode(text)
    modules = np.pad(modules, QUIET - ENCODER_QUIET, constant_values=255)
    scale = size // modules.shape[0]
    pixels = np.kron(modules, np.ones((scale, scale), np.uint8))
    start = (size - pixels.shape[0]) // 2
    image[:] = 255
    image[start:start + pixels.shape[0], start:start + pixels.shape[1], :3] = pixels[..., None]
    return np.ascontiguousarray(image[::-1])
