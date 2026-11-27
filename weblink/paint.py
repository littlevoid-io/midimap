"""The size a page painted at (`link.size`), and the request for one repaint (`link.repaint`): both between the host
and the page of its Web Render TOP."""
from __future__ import annotations

from typing import Any

REPAINT = {"type": "link.repaint"}


def painted(message: dict[str, Any]) -> tuple[int, int]:
    """The size a page painted at, in device pixels: its CSS size times `ratio` (`devicePixelRatio`)."""
    ratio = float(message.get("ratio", 1))
    return round(float(message.get("width", 0)) * ratio), round(float(message.get("height", 0)) * ratio)
