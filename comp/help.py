"""Help texts of the pars of the `Surface` and `Actions` pages."""
from __future__ import annotations

HELP = {
    "Active": "Off: the device is released (the XL3 leaves DAW mode) and input is ignored.",
    "Driver": "Device protocol. `generic`: any controller by its profile, without feedback. A driver table on the "
              "second input takes its place.",
    "Inport": "MIDI input port name. XL3: its second port (DAW).",
    "Outport": "MIDI output port name. XL3: its second port (DAW). Empty: no output (an input-only device).",
    "Profile": "Device profile (tsv): the controls with kind, grid position, MIDI source and feedback index. A profile "
               "table on the first input takes its place.",
    "Mapfile": "Map table file (tsv), synced both ways. Empty: the map lives in `table_map`. A file inside the project "
               "folder is stored relative to it.",
    "Root": "COMP the owner paths of the map targets are relative to.",
    "Follow": "On: the current operator of the network editor is auto-mapped (blue), from the control selected on the "
              "map, on the page shown. In memory only: off removes what was not saved to the map.",
    "Builtin": "On: auto-map and operator drops also map built-in pars, except those of the pages every operator of "
               "its family has (Common, Extensions).",
    "Closegaps": "On: when the pars of the auto-mapped operator change (a mode shows or hides some), or a control "
                 "is cleared or taken, its pars are laid out again without gaps. Off: they keep their controls.",
    "Pollalways": "On: the surface checks 4 times a second, also without auto-map: pars an operator gets later join "
                  "its group. Off: it checks only while `Follow Selection` is on or an operator is auto-mapped.",
    "Automapped": "The operator that is auto-mapped: its pars fill free controls.",
    "Page": "Current page of the map. One past the last page is an empty page to fill. Device: Shift + next page shows "
            "the last page, Shift + previous page the first one.",
    "Pages": "Number of pages, the empty page included while it is shown.",
    "Map": "Screen map (`view`): a page in a Web Render TOP, served on 127.0.0.1. Off: no server, no browser process.",
    "Mode": "Mode of the screen map, for every page. Edit: change the mapping. Perform: the cells drive their "
            "controls.",
    "Editdrive": "On: in Edit, a press on the LED of a button, the track of a fader or the arc of an "
                 "encoder drives it, as in Perform; the rest of the cell still selects and drags.",
    "Showhardwarepositions": "On: the screen map shows where each bound encoder and fader sits on the device, and the "
                     "travel left until pickup. Off: values only. For every page.",
    "Mapremote":"On: other machines reach the screen map at `Map URL`. No TLS: for trusted networks only.",
    "Mapurl": "Address of the screen map for another machine, with `Map Key` while `Require Key` is on.",
    "Mapkeyed": "On: a page needs `Map Key` in its address to load and to connect. Off: every machine that reaches "
                "the port opens and drives the map; with `Map From Network` on, the whole network.",
    "Mapkey": "Key of the screen map, saved with the project. Letters, digits, - and _. Empty at start: a new one is "
              "made. A change closes the open pages.",
    "Mapqr": "Open a window with the QR code of `Map URL`, its link and a Copy button. Does nothing while `Map URL` is empty (`Map From Network` off).",
    "Mapport": "Port of the screen map. One per surface COMP.",
    "Openmap": "Open the screen map in a window.",
    "Maprebuild": "For work on the page: build it again from `web` (needs Node), start its browser again and load it.",
    "Ledminencoder": "Brightness of the LED of an encoder at its minimum. It grows from here to the full color of its "
                     "binding with its value (XL3).",
    "Ledminbutton": "Brightness of the LED of a button that is off (XL3). Button LEDs look dimmer than encoder LEDs "
                    "at low levels.",
    "Relative": "Encoders send ticks instead of positions (XL3). Off: the surface sets their positions.",
    "Reload": "Read the profile and the map again and restart the device. The device also restarts by itself when a "
              "device is connected to or disconnected from the computer.",
    "Status": "Device and table state.",
    "Missing": "Map targets that bind nothing: not found below `Root`, or an action on an encoder or a fader.",
    "Presetfolder": "Folder of the presets: a map and a values file each, and those of the live state (`_live`). A "
                    "folder inside the project folder is stored relative to it (default `presets`). Empty: the "
                    "project folder.",
    "Preset": "The current preset: its map and values are what reset brings back and what changes are marked against. "
              "A pick recalls it. Empty or `Live`: the live state, a free edit without a preset, kept in its own "
              "files. A project save writes the current preset or the live state.",
    "Marks": "On: controls that differ from the current preset are marked on the screen map, and a dot shows beside "
             "its name. Off: no change marks; recall warnings still show.",
}
# Page `Actions`: what a pulse does; a drop of the par on a button of the screen map binds its action (`DROP`).
DROP = " Drop it on a button of the screen map to bind the action there."
HELP |= {name: text + DROP for name, text in {
    "Pagenext": "Show the next page, up to the empty page after the last one.",
    "Pageprevious": "Show the page before.",
    "Presetnext": "Recall the next preset by name; from the live state the first.",
    "Presetprevious": "Recall the previous preset by name; from the live state the last.",
    "Presetnew": "Save the surface as a new preset (`preset01`, `preset02`, ...), which becomes current.",
    "Presetsave": "Save the surface into the current preset. Does nothing in the live state.",
    "Presetreset": "Recall the current preset: map and values. Does nothing in the live state.",
}.items()}
