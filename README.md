# Midimap

Web-based GUI to quickly edit and preview MIDI controller mappings in TouchDesigner and web apps.

![The panel in TouchDesigner, in a browser and on a phone](docs/screenshots/hosts.png)

## Features

- Drag entire sets of parameters directly onto MIDI controls
- TouchDesigner and web support (lil-gui, Tweakpane, DialKit)
- Assign colors, groups and mapping curves to controls
- Soft takeover, pagination, presets

![Curve](docs/screenshots/curve.png)

## TouchDesigner

Requires TouchDesigner `2025.33230` or later.

1. Download `midimap.tox` from the [latest release](https://github.com/littlevoid-io/midimap/releases/latest).
2. Drag it into your network.
3. Plug in the controller.
4. Pulse `Panelopen`.
5. Drag an operator onto the panel.

To use a phone, turn `Panelnetworkaccess` on and open `Panelurl`. Trusted networks only.

## Web

Requires Node 20.19 or 22.12+, and Chrome or Edge.

1. `npm install @littlevoid/midimap`
2. Add `midimap()` from `@littlevoid/midimap/vite` to the Vite plugins.
3. `const midimap = createMidimap()`
4. `midimap.add(dialkitAdapter(panel))`
5. `mountPanel(element, midimap.transport)`
6. Allow MIDI access in the browser.
7. Drag a folder onto the panel.

Other GUIs: [web/README.md](web/README.md).

## Supported devices

- Novation Launch Control XL 3
- Arturia MiniLab 3

From vendor documents, not tested on hardware:

- DJ TechTools Midi Fighter Twister
- Akai Professional MPD218

## Adding a device

### Via AI agent

Paste into a coding agent in your project:

```text
Add my <device> to Midimap: follow https://github.com/littlevoid-io/midimap/blob/main/docs/new-device.md and write the device to devices/<id>/ in this project.
```

With the device plugged in, the agent tests it through TouchDesigner's MCP server.

### Manually

1. Copy `src/midimap/devices/mft` to `devices/<id>` in your project.
2. List the controls in `profile.tsv`.
3. Set name, ports and LED feedback in `driver.tsv`.
4. In a clone of this repo: `uv run python -m tools.profilecheck <project>/devices/<id>/profile.tsv`
5. Pulse `Reload`, then pick the device in `Driver`.
