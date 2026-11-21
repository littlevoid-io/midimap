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
    "Follow": "On: the current operator of the network editor is auto-mapped (blue), on the page shown. In memory only.",
    "Closegaps": "On: auto-mapped parameters move up into controls that were cleared or taken. Off: they stay.",
    "Automapped": "The operator that is auto-mapped: its custom pars fill free controls.",
    "Page": "Current page of the map. One past the last page is an empty page to fill.",
    "Pages": "Number of pages, the empty page included while it is shown.",
    "Map": "Screen map (`view`): a page in a Web Render TOP, served on 127.0.0.1. Off: no server, no browser process.",
    "Mapremote": "On: other machines reach the screen map at `Map URL`. No TLS: for trusted networks only.",
    "Mapurl": "Address of the screen map for another machine. Its key changes with every start.",
    "Mapqr": "Open a window with the QR code of `Map URL`. Does nothing while `Map URL` is empty (`Map From Network` off).",
    "Mapport": "Port of the screen map. One per surface COMP.",
    "Openmap": "Open the screen map in a window.",
    "Relative": "Encoders send ticks instead of positions (XL3). Off: the surface sets their positions.",
    "Reload": "Read the profile and the map again and restart the device.",
    "Status": "Device and table state.",
    "Missing": "Map targets that are not found below `Root`.",
}
