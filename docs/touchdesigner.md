# Midimap in TouchDesigner

Midimap is one COMP you drop into a project. Open its panel, drag operators or pars onto the virtual controller, and the use your physical inputs to drive those pars. Under the hood the COMP listens to the MIDI ports, writes values straight into the target pars, and keeps the map and presets as text files next to your project. The panel is a web page the COMP serves itself, so it can be opened on other devices too.

Every par explains itself in its help text; this page covers what spans several of them. Internals: [dev/touchdesigner-host.md](dev/touchdesigner-host.md).

## Entry points

| To | Use |
|---|---|
| Add Midimap to a project | The release tox, or a submodule ([example](../examples/touchdesigner/README.md)) |
| Map and edit | `Panelopen`, then drag operators or pars onto the panel ([mapping](mapping.md)) |
| Read control values in the network | Page `Controls`: one par per control, bound to its current target |
| Run an action from a script or another COMP | Pulse a par of page `Actions` ([layers and actions](layers.md)) |
| Use a controller Midimap does not know | A device folder in `Devicefolder` ([device folders](device.md#device-folders)) |
| Set a device up from the network | Tables on input 0 (profile) and input 1 (driver) ([formats](formats.md)) |
| Edit maps and presets as text | `Mapfile` and the files in `Presetfolder` ([formats](formats.md)) |

## What you can do

Keep the map in git:

- Map and presets are tsv files in the project folder, written only when their text changes.
- The map file follows every edit; presets are written when you save them.
- A project save (Ctrl+S, `project.save()`) also writes the current preset or the live state. A tox save does not.

Map without changing your network:

- Targets stay plain, editable pars; nothing is added to their COMPs.
- Rename or move an operator, or rename a par, and its rows follow ([renames](presets.md#target-renames)).
- Delete a target and its row waits in `Unbound`; it binds again when the target is back.
- Paths are relative to `Root`: move a network together with its midimap COMP and the map still fits.

Work without a controller:

- The panel maps and drives on its own. Turn `Autoreconnect` off to stop the search for a device.

Use the panel from a phone or another machine:

1. Turn `Panelnetworkaccess` on.
2. Open `Panelurl`, or scan the QR code of `Panelshowqrcode`.

Keep the phone's screen on, and encrypt the connection:

1. Turn `Panelsecure` on. The first time it makes a certificate (needs Node and the `web` folder of the repo).
2. Open the new `Panelurl`; accept the browser's certificate warning once.

## Gotchas

- Pars driven by an expression or an export are not written.
- Several midimap COMPs share one preset folder and map file unless `Presetfolder` and `Mapfile` differ.
- Each COMP serves its own panel; the second takes the next free port after 9981.
- The panel address carries `Panelkey`; without it, page and socket are refused.
- Without `Panelsecure`, key and edits cross the network in plain text. Trusted networks only.
- The certificate is self-signed: the browser cannot tell this machine from another until you accept it.
- Browsers keep the screen on only over https; a phone in battery saver may still refuse.
- Changing the key closes every open panel.
- A `driver.py` runs only from a device folder on disk, never from a table or the network.
- Something not working: [troubleshooting](troubleshooting.md).
