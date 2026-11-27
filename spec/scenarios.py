"""The scenarios of the event traces (`trace.py`): a setup and the inputs played on it, `{kind: value}` each. Kinds:
`midi` (device bytes), `panel` (a `ToHost` message), `drop` (pars and operators dropped on the panel), `history`
(`undo`, `redo`), `follow` (an operator selected in the network), `field` (`[name, value]`: a field of the store set by
the program of the host and reported, `core/fields.py`), `act` (an action the program of the host runs: a par of page
`Actions`), `relight` (the LED floors changed; value unused), `wait` (seconds on the clock of the device), `reconnect`
(a device was connected or disconnected; value unused), `load` (the tables read again; value: `restart`). Each setup
lists the MIDI ports the host sees, sets none (the host finds them by name) and starts the device; its `answer` comes
one frame later. XL3 bytes: encoders `k1`.. on channel 16 from CC 13 (0xBF), faders `s1`.. from CC 5, page buttons CC
106 and 107 on channel 1 (0xB0), the DAW mode answer note 12 on channel 16 (0x9F), identity requests and answers in
universal SysEx (`F0 7E`)."""
from __future__ import annotations

from typing import Any

ENCODER, BUTTON = 0xBF, 0xB0
PAGE_DOWN = 107
DAW_ON = [0x9F, 12, 127]
# An identity request, and the answer of the XL3 to one (`drivers/identity.py`).
IDENTITY_REQUEST = [0xF0, 0x7E, 0x7F, 0x06, 0x01, 0xF7]
IDENTITY_ANSWER = [0xF0, 0x7E, 0x00, 0x06, 0x02, 0x00, 0x20, 0x29, 0x48, 0x01, 0x00, 0x01, 0x01, 0x02, 0x0C, 0x1B, 0xF7]
# Seconds between the identity requests of a host (`core/sharing.py`); a found port pair has to answer the start
# (`core/detection.py`); a device change settles (`core/connection.py`).
PERIOD, TRY, SETTLE = 2.0, 1.0, 0.5
# The MIDI ports a host on Windows sees with one XL3 plugged in (2026-11-26).
PORTS = {"inputs": ["loopMIDI Port", "LCXL3 1 MIDI", "MIDIIN2 (LCXL3 1 MIDI)"],
         "outputs": ["Microsoft GS Wavetable Synth", "loopMIDI Port", "LCXL3 1 MIDI", "MIDIOUT2 (LCXL3 1 MIDI)",
                     "MIDIOUT3 (LCXL3 1 MIDI)", "MIDIOUT4 (LCXL3 1 MIDI)"]}
# The MIDI ports a host on Windows sees with one MiniLab 3 plugged in (2026-11-27): no unit number.
MINILAB_PORTS = {"inputs": ["Minilab3", "MIDIIN2 (Minilab3)", "MIDIIN3 (Minilab3)", "MIDIIN4 (Minilab3)"],
                 "outputs": ["Minilab3", "MIDIOUT2 (Minilab3)", "MIDIOUT3 (Minilab3)", "MIDIOUT4 (Minilab3)"]}
# The MIDI ports a host on Windows sees with one Midi Fighter Twister: its USB product string, no unit number (not
# probed, `devices/mft/notes.md`).
TWISTER_PORTS = {"inputs": ["loopMIDI Port", "Midi Fighter Twister"],
                 "outputs": ["Microsoft GS Wavetable Synth", "loopMIDI Port", "Midi Fighter Twister"]}
# The MiniLab answer to its DAW connect: the pad bank report, bank A.
MINILAB_READY = [0xF0, 0x00, 0x20, 0x6B, 0x7F, 0x42, 0x02, 0x00, 0x40, 0x63, 0x00, 0xF7]
OWNERS = {"noise1": {"Amp": 0.0, "Seed": 0.5}, "geo1": {"Tx": 0.0}}
# Seconds of one frame at 60 frames per second.
FRAME = 1 / 60


def setup(rows: list[dict[str, Any]], answer: list[int] | None = DAW_ON, **flags: bool) -> dict[str, Any]:
    """The XL3 on the `PORTS` of Windows with its default rows, the operators of `OWNERS`, then `rows`; `Active` on and
    the `answer` of the device to the start."""
    return {"device": "lcxl3", "ports": PORTS, "owners": OWNERS, "defaults": True, "rows": rows,
            "flags": {"Active": True, **flags}, "answer": answer}


def row(control: str, target: str, **fields: Any) -> dict[str, Any]:
    """A row of the map by its `Row` fields."""
    return {"control": control, "target": target, **fields}


def assign(control: str, action: str, shift: bool = False, preview: bool = False) -> dict[str, Any]:
    """An action from the menu of `control` (`update` with `action`); `preview`: only asked for."""
    update = {"type": "update", "target": {"kind": "control", "name": control},
              "properties": {"action": action, **({"shift": True} if shift else {})}}
    return {"panel": {"type": "preview", "id": 1, "edit": update} if preview else update}


def act(action: str, kind: str, name: str = "", control: str = "", page: int = 0) -> dict[str, Any]:
    message = {"type": "act", "action": action, "target": {"kind": kind, "name": name}, "control": control,
               "insert": False, "page": page}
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
            {"drop": {"pars": ["noise1:Seed"], "owners": [], "u": 0.5, "v": 0.5}},
            {"panel": {"type": "hit", "id": 1, "control": "k2", "insert": False}},
            {"midi": [ENCODER, 14, 100]},
        ],
    },
    "groups": {
        "about": "Two operators dropped on the panel: one group each, in their order, from the control the page hit on",
        "setup": setup([row("k1", "noise1:Amp")]),
        "steps": [
            {"drop": {"pars": [], "owners": ["geo1", "noise1"], "u": 0.3, "v": 0.5}},
            {"panel": {"type": "hit", "id": 1, "control": "k2", "insert": False}},
            {"history": "undo"},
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
        "about": "Page turns by the device and by the panel, a page move and its undo; the encoder writes the target "
                 "of the page shown",
        "setup": setup([row("k1", "noise1:Amp", page=1), row("k1", "noise1:Seed", page=2)]),
        "steps": [
            {"midi": [BUTTON, PAGE_DOWN, 127]},
            {"midi": [BUTTON, PAGE_DOWN, 0]},
            {"midi": [ENCODER, 13, 32]},
            {"panel": {"type": "page", "step": -1}},
            {"midi": [ENCODER, 13, 96]},
            act("move", "page", "1", page=2),
            {"history": "undo"},
            {"midi": [ENCODER, 13, 0]},
        ],
    },
    "program": {
        "about": "Actions the program of the host runs and a relight: a page turn, a new preset, a turn that changes "
                 "nothing",
        "setup": setup([row("k1", "noise1:Amp", page=1), row("k1", "noise1:Seed", page=2)]),
        "steps": [
            {"act": "page.next"},
            {"relight": None},
            {"act": "preset.new"},
            {"act": "page.previous"},
            {"act": "page.previous"},
        ],
    },
    "device": {
        "about": "Start: a report from before it is a leftover, input waits for the answer. Two device changes "
                 "settle into one reconnect. A load binds again; a load with a restart starts the device again",
        "setup": setup([row("k1", "noise1:Amp")], answer=None),
        "steps": [
            {"midi": DAW_ON},
            {"midi": [ENCODER, 13, 64]},
            {"wait": FRAME},
            {"midi": DAW_ON},
            {"midi": [ENCODER, 13, 64]},
            {"reconnect": None},
            {"wait": 0.25},
            {"reconnect": None},
            {"wait": 0.25},
            {"wait": 0.25},
            {"wait": FRAME},
            {"midi": DAW_ON},
            {"load": False},
            {"load": True},
        ],
    },
    "sharing": {
        "about": "Another host on the device: the answer to the own identity request counts, a second answer shows the "
                 "note; requests every period; the note goes once no sign came for a while; a request received shows it",
        "setup": setup([row("k1", "noise1:Amp")]),
        "steps": [
            {"midi": IDENTITY_ANSWER},
            {"midi": IDENTITY_ANSWER},
            {"wait": PERIOD},
            {"wait": PERIOD},
            {"wait": PERIOD},
            {"midi": IDENTITY_REQUEST},
        ],
    },
    "detect": {
        "about": "Ports found by name: the DAW pair first, the next pair when the start gets no answer, the DIN outputs "
                 "never; after the last pair the ports close; a device change starts again, the answer keeps the pair",
        "setup": setup([], answer=None),
        "steps": [
            {"wait": TRY},
            {"wait": TRY},
            {"wait": TRY},
            {"wait": TRY},
            {"reconnect": None},
            {"wait": SETTLE},
            {"wait": FRAME},
            {"midi": DAW_ON},
            {"wait": TRY},
        ],
    },
    "fields": {
        "about": "Fields of the store set by the program of the host: a page, its report again, and the end of Follow",
        "setup": setup([row("k1", "noise1:Amp", page=1), row("k1", "noise1:Seed", page=2)], Followselection=True),
        "steps": [
            {"field": ["Page", 2]},
            {"field": ["Page", 2]},
            {"midi": [ENCODER, 13, 32]},
            {"follow": "geo1"},
            {"field": ["Followselection", False]},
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
    "actions": {
        "about": "Actions from the menu of a button: on every page, refused on an encoder, on the Shift layer, undone",
        "setup": setup([row("k1", "noise1:Amp")]),
        "steps": [
            assign("b1", "page.previous"),
            assign("k1", "page.next", preview=True),
            assign("b2", "layer.2", shift=True),
            {"history": "undo"},
            {"midi": [BUTTON, 37, 127]},
            {"midi": [BUTTON, 37, 0]},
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
    "tables": {
        "about": "A device of tables only, the Midi Fighter Twister: its port found without a unit number, the start of "
                 "its table (bank 1), absolute encoders, a push toggle sent back as its value",
        "setup": {"device": "mft", "ports": TWISTER_PORTS, "owners": OWNERS, "defaults": True,
                  "rows": [row("k1", "noise1:Amp"), row("k1press", "geo1:Tx", mode="toggle")],
                  "flags": {"Active": True}, "answer": None},
        "steps": [
            {"midi": [0xB0, 0, 32]},
            {"midi": [0xB0, 0, 127]},
            {"midi": [0xB1, 0, 127]},
            {"midi": [0xB1, 0, 0]},
            {"midi": [0xB1, 0, 127]},
        ],
    },
    "minilab": {
        "about": "The MiniLab 3 on its Python driver: its plain ports found without a unit number, the DAW connect and "
                 "the identity request, pad colours and display text once the bank report answers, absolute knobs "
                 "beside a main encoder of offset ticks (65 up one, 62 down two), a pad toggle lighting its pad",
        "setup": {"device": "minilab3", "ports": MINILAB_PORTS, "owners": OWNERS, "defaults": True,
                  "rows": [row("k1", "noise1:Amp"), row("main", "noise1:Seed"), row("p1", "geo1:Tx", mode="toggle")],
                  "flags": {"Active": True}, "answer": MINILAB_READY},
        "steps": [
            {"midi": [0xB0, 86, 32]},
            {"midi": [0xB0, 28, 65]},
            {"midi": [0xB0, 28, 62]},
            {"midi": [0x99, 36, 100]},
            {"midi": [0x89, 36, 0]},
        ],
    },
}
