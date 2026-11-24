"""Keys with Ctrl for the page of `webrender`. `sendKey` drops the Ctrl flag (TouchDesigner 2025.33230: the page
gets `ctrlKey` false and a wrong `code`), so such a key reaches the page as a `keydown` event of its own."""
from __future__ import annotations

import json

EVENT = ("(document.activeElement??document.body).dispatchEvent(new KeyboardEvent('keydown',"
         "{{key:{key},ctrlKey:true,shiftKey:{shift},bubbles:true,cancelable:true}}))")


def chord(key: str, shift: bool) -> str:
    """The script that gives the focused element of the page a `keydown` of `key` with Ctrl held."""
    return EVENT.format(key=json.dumps(key), shift=json.dumps(shift))
