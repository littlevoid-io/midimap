"""Help texts of the pars of the `Midimap`, `Panel`, `Map`, `Device` and `Actions` pages."""
from __future__ import annotations

PORT = ("MIDI port name. Both empty (default): the driver finds the ports of the device by their names and keeps the "
        "pair that answers. Set: used as set; one set and the other empty: no port there. The menu lists the ports "
        "TouchDesigner sees, also after a device is plugged in. Any name can be typed.")
USED = "The port open now: the one set, or the one found while both ports are empty. Empty: none."
LED_MIN = ("On supported devices only. LED brightness at the lowest value, or of a button that is off. Default: that "
           "of the driver in use.")
HELP = {
    "Active": "Off: the device is released (it leaves its host mode) and input is ignored.",
    "Autoreconnect": "On (default): while the device is not connected or does not answer, midimap looks for it "
                     "again after 1 s, then twice as long each time, at most every 30 s. Each try reads the MIDI "
                     "port list on the main thread (about 0.3 ms) and, with the ports present, opens them and sends "
                     "the start message. Without a controller it keeps trying every 30 s: turn it off for a project "
                     "that runs without one.",
    "Driver": "How midimap talks to the device. Automatic (default): the first device whose ports are present, else "
              "Generic. Then one item per device folder, built in or in `Devicefolder`. Generic: any controller its "
              "profile describes, without LEDs. A table on `in_driver` replaces it.",
    "Driverused": "The device in use: the one `Driver` names, or the one Automatic found.",
    "Devicefolder": "Folder of the project's devices: a folder `<id>` each with `profile.tsv`, `driver.tsv` and an "
                    "optional `driver.py`, read at start and at `Reload`. One of a built-in id replaces it. A relative "
                    "path starts at the project folder (default `devices`).",
    "Profile": "The device's controls as a tsv file: kind, grid position, MIDI message, LED. Default: the profile of "
               "the device in use (`Driverused`). A table on `in_profile` replaces it.",
    "Inport": PORT,
    "Outport": PORT,
    "Inportused": USED,
    "Outportused": USED,
    "Relativeencoders": "On supported devices only. On: encoders send steps, not positions. Off: midimap sets "
                        "their positions.",
    "Ledminencoder": LED_MIN,
    "Ledminbutton": LED_MIN,
    "Reload": "Read the device folders, the profile and the map again and restart the device. Plugging a device in "
              "or out also restarts it.",
    "Status": "What the device is doing, or the last table error.",
    "Mapfile": "The map as a tsv file, kept in step with `table_map`. A relative path starts at the project folder. "
               "Empty: the map lives only in `table_map`.",
    "Root": "Map targets are paths relative to this COMP.",
    "Page": "The map page in use. One past the last is an empty page to fill.",
    "Layer": "The current layer, shown and edited, on the device too. 1 is the base layer; one past the last is an "
             "empty layer to fill. While a layer button is held its layer is shown (Shift Layer: the one above).",
    "Pages": "Number of pages, the empty page included while it is shown.",
    "Unbound": "Map targets that bind nothing: not found below `Root`, or an action on an encoder or a fader.",
    "Builtinpars": "On: followed and dropped operators also map built-in pars, except the pages every operator of the "
                   "family has.",
    "Dropoperator": "What a dropped operator maps. All Pars as One Group: one group, named by the operator. Grouped by "
                    "Page: one group per parameter page, named `<operator>:<page>`. Current Page Only: the page its "
                    "parameter dialog shows. Alt held at the drop takes another item: Current Page Only from the "
                    "first, All Pars as One Group from the other two. Alt and Shift take the remaining one. Alt with "
                    "a dropped par maps the page it sits on.",
    "Dropinsequence": "How a dropped operator or page is laid out, and its group when it is moved, sorted or gets a "
                      "new par. Off: by type, toggles and pulses on buttons, everything else on encoders, then "
                      "faders. On (default): in parameter order on the control it is dropped on and those after it, of "
                      "any kind.",
    "Encoderstepthreshold": "While `Encodersteps` is on: the steps of the encoder that make one step of an int or a "
                            "menu (default 4). Steps the other way take back those not used yet. 1: every step of "
                            "the encoder counts.",
    "Encodertogglethreshold": "While `Encodersteps` is on: the steps of the encoder one way that switch a toggle "
                              "(default 1). Steps the other way start the count again.",
    "Encodersteps": "Toggles, ints and menus on an encoder. On (default): the value moves by steps of the encoder. A "
                    "toggle is on after `Encodertogglethreshold` steps clockwise and off after as many counter-clockwise; an int or a menu "
                    "moves one value per `Encoderstepthreshold` steps and stops at the ends of its range. With `Relativeencoders` the "
                    "encoder turns without an end; else midimap puts it back to the middle when its travel runs "
                    "out. Off: the travel of the encoder covers the range, and a toggle switches at the middle.",
    "Pollalways": "On: check for new pars 4 times a second, so pars an operator gains join its group. Off: check only "
                  "while an operator is followed.",
    "Presetfolder": "Folder of the presets: a map and a values file each, and those of the live state (`_live`). A "
                    "folder inside the project folder is stored relative to it (default `presets`). Empty: the "
                    "project folder.",
    "Preset": "The current preset. Picking one recalls it; Reset goes back to it; change marks compare against it. "
              "Live: no preset.",
    "Changemarks": "On: the panel marks controls that differ from the current preset. Off: no marks; recall warnings "
                   "still show.",
    "Undovalues": "On: a value change by a control is an undo step, one per parameter and gesture (writes less than 1 s "
                  "apart, 3 s at most). Off: values are not undone.",
    "Followselection": "On: the operator selected in the network editor is mapped (blue), starting at the control "
                       "selected on the panel. Off: removes what was not saved to the map.",
    "Followedoperator": "The operator that is followed: its pars fill free controls.",
    "Followclosegaps": "What: pars of the followed operator move up to fill empty controls. When: the operator shows "
                       "or hides pars, or a control is cleared or taken. Off: each par keeps its control.",
}
# The panel: section `Panel` of page `Midimap`, and page `Panel`.
HELP |= {
    "Panelactive": "The panel: a web page served on 127.0.0.1 and shown in a Web Render TOP. Off: no server, no "
                   "browser.",
    "Panelmode": "Mode of the panel, for every page. Edit: change the mapping. Perform: the cells drive their "
                 "controls.",
    "Paneldriveinedit": "On: in Edit mode, a button's LED, a fader's track and an encoder's arc drive the control, as "
                        "in Perform.",
    "Panelhardwarepositions": "On: show where each bound encoder and fader sits on the device, and how far it must "
                              "move to pick up the value.",
    "Panelport": "Port of the panel. Each midimap COMP needs its own.",
    "Panelopen": "Open the panel in a window where it was (page Panel: X, Y, Width, Height); an open one comes to "
                 "the front.",
    "Panelwidth": "Width of the panel window in panel units (pixels at 100 % display scaling). Follows the open "
                  "window; a project save keeps it.",
    "Panelheight": "Height of the panel window in panel units. Follows the open window; a project save keeps it.",
    "Panelx": "Left edge of the panel window, from the left of the primary display, in panel units. Follows the open "
              "window when a resize ends, the pointer enters or leaves it, and before a project save.",
    "Panely": "Bottom edge of the panel window, from the bottom of the primary display, in panel units. Follows the "
              "open window as X does.",
    "Panelkeyrequired": "On: a page needs `Key` in its address. Off: anyone who reaches the port can open and drive "
                        "the panel.",
    "Panelkey": "Key of the panel, saved with the project. Letters, digits, - and _. Empty at start: a new one is "
                "made. A change closes the open pages.",
    "Panelnetworkaccess": "On: other machines can open the panel at `URL`. Not encrypted unless `HTTPS` is on: "
                          "trusted networks only. Off: also closes the QR window.",
    "Panelsecure": "On: the panel is served over HTTPS with a certificate of this machine, made at the first use "
                   "(needs Node). A browser on another machine warns once: accept it there. Lets a phone keep its "
                   "screen on. Open pages must load the new `URL`.",
    "Panelwarning": "Set while `Network Access` is on and `Key Required` off: anyone who reaches the port can open "
                    "and drive the panel. The panel page shows it too.",
    "Panelurl": "Address of the panel for other machines, with the key while `Key Required` is on.",
    "Panelshowqrcode": "Open a window with the QR code of `URL`, the link and a Copy button. Needs `Network Access` "
                       "on.",
    "Version": "Version of the midimap code that runs.",
    "Versionnote": "Set when this COMP was saved with another version than the code that runs: save it again from a "
                   "default state.",
    "Build": "Where this COMP comes from: `source` (the files of the repo), or the git commit of an exported tox.",
    "Rebuildpanel": "For work on the page: build it again from `web` (needs Node), then reload it.",
    "Exporttox": "For work on midimap: write it as one tox without files (`midimap.tox`) to `Export Path`. The "
                 "source COMP does not change.",
    "Exportpath": "File the export writes, relative to the project folder or absolute. Default: "
                  "`dist/midimap.tox` in the folder of `midimap.tox`.",
}
# Page `Actions`: what a pulse does; a drop of the par on a button of the panel binds its action (`DROP`).
DROP = " Drop it on a button of the panel to bind the action there."
HELP |= {name: text + DROP for name, text in {
    "Pagenext": "Show the next page, up to the empty page after the last one.",
    "Pageprevious": "Show the page before.",
    "Pagefirst": "Show the first page.",
    "Pagelast": "Show the last page with bindings.",
    "Layerprevious": "Make the layer before current, down to 1.",
    "Layernext": "Make the next layer current, up to the empty layer after the last one.",
    "Presetnext": "Recall the next preset by name; from the live state the first.",
    "Presetprevious": "Recall the previous preset by name; from the live state the last.",
    "Presetnew": "Save midimap as a new preset (`preset01`, `preset02`, ...), which becomes current.",
    "Presetsave": "Save midimap into the current preset. Does nothing in the live state.",
    "Presetreset": "Recall the current preset: map and values. Does nothing in the live state.",
}.items()}
HELP["Actionshead"] = ("Drag a pulse of this page by its label onto a button of the panel: that button runs the "
                       "action. Encoders and faders refuse it. Pulsed here, it runs the action once.")
HELP["Actionowners"] = ("Operators whose pulse pars are actions: listed on the menu of a panel button (right click, "
                        "under the operator's name), bound to buttons only, not mapped by Follow. A COMP lists its "
                        "custom pulses; any other operator its built-in ones too.")
