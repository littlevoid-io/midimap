"""Help texts of the pars of the `Surface` page."""
from __future__ import annotations

HELP = {
    "Active": "Off: the device is released (the XL3 leaves DAW mode) and input is ignored.",
    "Driver": "Device protocol. `generic`: any controller by its profile, without feedback.",
    "Inport": "MIDI input port name. XL3: its second port (DAW).",
    "Outport": "MIDI output port name. XL3: its second port (DAW).",
    "Profile": "Device profile (tsv): the controls with kind, grid position, MIDI source and feedback index.",
    "Mapfile": "Map table file (tsv), synced both ways. Empty: the map lives in `table_map`.",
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
    "Page": "Current page of the map. One past the last page is an empty page to fill. Device: Shift + next page adds "
            "a page, Shift + previous page removes the current one.",
    "Pages": "Number of pages, the empty page included while it is shown.",
    "Map": "Screen map (`view`): a page in a Web Render TOP, served on 127.0.0.1. Off: no server, no browser process.",
    "Mapremote": "On: other machines reach the screen map at `Map URL`. No TLS: for trusted networks only.",
    "Mapurl": "Address of the screen map for another machine. Its key changes with every start.",
    "Mapqr": "Open a window with the QR code of `Map URL`. Does nothing while `Map URL` is empty (`Map From Network` off).",
    "Mapport": "Port of the screen map. One per surface COMP.",
    "Openmap": "Open the screen map in a window.",
    "Maprebuild": "For work on the page: build it again from `web` (needs Node), start its browser again and load it.",
    "Ledminencoder": "Brightness of the LED of an encoder at its minimum. It grows from here to the full color of its "
                     "binding with its value (XL3).",
    "Ledminbutton": "Brightness of the LED of a button that is off (XL3). Button LEDs look dimmer than encoder LEDs "
                    "at low levels.",
    "Relative": "Encoders send ticks instead of positions (XL3). Off: the surface sets their positions.",
    "Reload": "Read the profile and the map again and restart the device.",
    "Status": "Device and table state.",
    "Missing": "Map targets that are not found below `Root`.",
}
