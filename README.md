# Midimap

Interactive GUI to quickly map and edit MIDI controls with drag-and-drop OP, par and folder support for TouchDesigner and web ([lil-gui](https://lil-gui.georgealways.com/), [Tweakpane](https://tweakpane.github.io/docs/), [Dialkit](https://www.dialkit.dev/)).

![The panel in TouchDesigner, in a browser and on a phone](docs/screenshots/hosts.png)

## Features

- Visual representation of bound parameters and values
- Drag parameters directly onto MIDI controls
- Assign colors, groups and mapping curves to controls
- Soft takeover, pagination, presets
- TD and web support via a shared [`pyodide`](https://github.com/pyodide/pyodide) core

![Curve](docs/screenshots/curve.png)

## TouchDesigner

Requires TouchDesigner `2025.33230` or later.

1. Download `midimap.tox` from the [latest release](https://github.com/littlevoid-io/midimap/releases/latest)
2. Drag it into your network
3. Plug in the controller
4. Pulse `Open Panel`
5. Drag an operator onto the panel

To use a phone, turn `Panelnetworkaccess` on and open `Panelurl`. Trusted networks only.

## Web

Requires Node 20.19 or 22.12+, and Chrome or Edge.

1. `npm i @littlevoid/midimap`
2. Add the `midimap()` Vite plugin:
	```js
	import { defineConfig } from 'vite';
	import { midimap } from '@littlevoid/midimap/vite';
	export default defineConfig({
		plugins: [midimap()],
		build: { chunkSizeWarningLimit: 1024 }, // optional
	});
	```
3. Add Midimap to your app:
	```js
	const midimap = createMidimap();
	midimap.add(dialkitAdapter(panel)); // or lilgui, Tweakpane
	mountPanel(element, midimap.transport);
	```
4. Allow MIDI access in the browser.
5. Drag pars from [lil-gui](https://lil-gui.georgealways.com/), [Tweakpane](https://tweakpane.github.io/docs/) or [Dialkit](https://www.dialkit.dev/) onto the panel

Supported GUIs, params from code and custom adapters: [web/README.md](web/README.md).

## Supported devices

MIDI devices are configured via profiles and drivers, which includes layouts, controls, LEDs, and status displays. 

Midimap supports these devices out of the box:

| Novation Launch Control XL 3 | Arturia MiniLab 3 |
|---|---|
| ![Novation Launch Control XL 3](docs/screenshots/devices/lcxl3.png) | ![Arturia MiniLab 3](docs/screenshots/devices/minilab3.png) |

From vendor documents, not tested on hardware:

| DJ TechTools Midi Fighter Twister | Akai Professional MPD218 |
|---|---|
| ![DJ TechTools Midi Fighter Twister](docs/screenshots/devices/mft.png) | ![Akai Professional MPD218](docs/screenshots/devices/mpd218.png) |

## Adding a device

### Via AI agent

Paste into a coding agent in your project:

```md
Add my <device> to Midimap: follow https://github.com/littlevoid-io/midimap/blob/main/docs/agents/new-device.md and write the device to devices/<id>/ in this project.
```

With the device plugged in, the agent tests it through TouchDesigner's MCP server.

### Manually

1. Copy `src/midimap/devices/mpd218` to `devices/<id>` in your project.
2. List the controls in `profile.tsv`.
3. Set name and ports in `driver.tsv`; `feedback value` for LEDs that take the control's own message.
4. In a clone of this repo: `uv run python -m tools.profilecheck <project>/devices/<id>/profile.tsv`
5. Pulse `Reload`, then pick the device in `Driver`.

## Development

Requires TouchDesigner, [uv](https://docs.astral.sh/uv/), Node and the [GitHub CLI](https://cli.github.com/).

### Run from source

1. `git submodule add https://github.com/littlevoid-io/midimap.git vendor/midimap` in your TouchDesigner project.
2. Put `vendor/midimap/src` on the Python path of the project.
3. Add a Base COMP and set `externaltox` to `vendor/midimap/src/midimap/midimap.tox`.
4. In `vendor/midimap`: `uv sync`, then `npm ci`.
5. After a change in `web/`: `npm run build -w web`.

### Release

1. Save the toxes from a default state ([how](docs/agents/saving-toxes.md)) and commit them.
2. `npm run release`
3. Approve the publish jobs on GitHub.
4. Publish the draft release.

More: [docs/dev/development.md](docs/dev/development.md). All docs: [docs/README.md](docs/README.md).
