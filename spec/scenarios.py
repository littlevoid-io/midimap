"""The scenarios of the event traces (`trace.py`): a setup and the inputs played on it, `{kind: value}` each. Kinds:
`midi` (device bytes), `panel` (a `ToHost` message), `drop` (pars dropped on the panel), `history` (`undo`, `redo`),
`follow` (an operator selected in the network). XL3 bytes: encoders `k1`.. on channel 16 from CC 13 (0xBF), faders
`s1`.. from CC 5, page buttons CC 106 and 107 on channel 1 (0xB0)."""
from __future__ import annotations

from typing import Any

ENCODER, BUTTON = 0xBF, 0xB0
PAGE_DOWN = 107
OWNERS = {"noise1": {"Amp": 0.0, "Seed": 0.5}, "geo1": {"Tx": 0.0}}


def setup(rows: list[dict[str, Any]], **flags: bool) -> dict[str, Any]:
    """The XL3 with its default rows, the operators of `OWNERS`, then `rows`."""
    return {"driver": "lcxl3", "owners": OWNERS, "defaults": True, "rows": rows, "flags": flags}


def row(control: str, target: str, **fields: Any) -> dict[str, Any]:
    """A row of the map by its `Row` fields."""
    return {"control": control, "target": target, **fields}


def act(action: str, kind: str, name: str = "", control: str = "") -> dict[str, Any]:
    message = {"type": "act", "action": action, "target": {"kind": kind, "name": name}, "control": control,
               "insert": False, "page": 0}
    return {"panel": message}


SCENARIOS: dict[str, dict[str, Any]] = {
    "move": {
        "about": "Encoder input writes; a fader off its value picks it up first; a page drives in perform only",
        "setup": setup([row("k1", "noise1:Amp"), row("s1", "geo1:Tx")]),
        "steps": [
            {"midi": [ENCODER, 13, 64]},
            {"midi": [ENCODER, 13, 127]},
            {"midi": [ENCODER, 5, 32]},
            {"panel": {"type": "drive", "control": "s1", "value": 0.25}},
            {"panel": {"type": "switch", "mode": "perform"}},
            {"panel": {"type": "drive", "control": "s1", "value": 0.25}},
        ],
    },
    "bind": {
        "about": "A par dropped on the panel binds to the control the page hit, which then moves it",
        "setup": setup([row("k1", "noise1:Amp")]),
        "steps": [
            {"drop": {"pars": ["noise1:Seed"], "u": 0.5, "v": 0.5}},
            {"panel": {"type": "hit", "id": 1, "control": "k2", "insert": False}},
            {"midi": [ENCODER, 14, 100]},
        ],
    },
    "follow": {
        "about": "The selected operator is followed: its pars bind to free controls",
        "setup": setup([], Followselection=True),
        "steps": [
            {"follow": "geo1"},
            {"midi": [ENCODER, 13, 127]},
            {"follow": "noise1"},
        ],
    },
    "pages": {
        "about": "Page turns by the device and by the panel; the encoder writes the target of the page shown",
        "setup": setup([row("k1", "noise1:Amp", page=1), row("k1", "noise1:Seed", page=2)]),
        "steps": [
            {"midi": [BUTTON, PAGE_DOWN, 127]},
            {"midi": [BUTTON, PAGE_DOWN, 0]},
            {"midi": [ENCODER, 13, 32]},
            {"panel": {"type": "page", "step": -1}},
            {"midi": [ENCODER, 13, 96]},
        ],
    },
    "layers": {
        "about": "A layer picked on the panel; the encoder writes the target of the layer shown",
        "setup": setup([row("k1", "noise1:Amp"), row("k1", "noise1:Seed", layer=2)]),
        "steps": [
            {"panel": {"type": "layer", "layer": 2}},
            {"midi": [ENCODER, 13, 32]},
            {"panel": {"type": "layer", "layer": 1}},
            {"midi": [ENCODER, 13, 96]},
        ],
    },
    "presets": {
        "about": "A preset of the live state is added, saved after a change and recalled",
        "setup": setup([row("k1", "noise1:Amp"), row("k2", "noise1:Seed")], Changemarks=True),
        "steps": [
            act("add", "preset"),
            {"midi": [ENCODER, 13, 64]},
            act("save", "preset", "preset01"),
            {"midi": [ENCODER, 13, 127]},
            {"midi": [ENCODER, 14, 0]},
            act("recall", "preset", "preset01"),
        ],
    },
    "undo": {
        "about": "A removed binding comes back by undo, goes again by redo and comes back again",
        "setup": setup([row("k1", "noise1:Amp"), row("k2", "noise1:Seed")]),
        "steps": [
            {"panel": {"type": "select", "controls": ["k1"]}},
            act("remove", "control", "k1"),
            {"history": "undo"},
            {"history": "redo"},
            {"history": "undo"},
            {"midi": [ENCODER, 13, 64]},
        ],
    },
}
