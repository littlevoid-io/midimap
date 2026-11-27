# @littlevoid/midimap

Maps the controls of a MIDI controller to the params of a web app: ranges, curves, pages, layers, presets, LED feedback and an editing panel. The midimap logic is Python, run in Pyodide in a worker.

- Version 0.1.0, alpha. Not on npm yet (planned: `npm install @littlevoid/midimap`).
- Devices: the Novation Launch Control XL 3 (`lcxl3`), the other shipped devices and the app's own device folders.
- Same Python core as the TouchDesigner host: [midimap](https://github.com/littlevoid-io/midimap).
- Docs: [browser host](https://github.com/littlevoid-io/midimap/blob/main/docs/browser.md), [adapters](https://github.com/littlevoid-io/midimap/blob/main/docs/adapters.md), [package](https://github.com/littlevoid-io/midimap/blob/main/docs/package.md).
- Licence: MIT.

## Install

- Node `^20.19.0 || >=22.12.0`.
- From a clone: `npm ci` in the root, then `npm pack` in `web/` (needs `uv`) writes `littlevoid-midimap-0.1.0.tgz`.
- Or link a clone: [local development](https://github.com/littlevoid-io/midimap/blob/main/docs/package.md#local-development).

```sh
npm install ./littlevoid-midimap-0.1.0.tgz
npm install lil-gui   # or tweakpane, or dialkit @littlevoid/little-dialkit, for their adapters
```

## Use

```ts
// vite.config.ts
import { defineConfig } from 'vite'
import { midimap } from '@littlevoid/midimap/vite'
export default defineConfig({ plugins: [midimap()] })
```

```ts
// main.ts
import GUI from 'lil-gui'
import { createMidimap, mountPanel } from '@littlevoid/midimap'
import { lilGuiAdapter } from '@littlevoid/midimap/lil-gui'

const params = { speed: 1, mode: 'orbit' }
const gui = new GUI({ title: 'camera' })
gui.add(params, 'speed', 0, 4, 0.01)
gui.add(params, 'mode', ['orbit', 'fly'])

const midimap = createMidimap() // asks for Web MIDI with SysEx
midimap.add(lilGuiAdapter(gui))
mountPanel(document.getElementById('panel')!, midimap.transport)
midimap.bind(['camera:speed'], 'k1') // or drag a row or folder of the GUI onto the panel: its tab, or Alt
```

## Entries

| Import                          | Content                                                                                                                                                        |
| ------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `@littlevoid/midimap`           | `createMidimap`, `mountPanel`, `ObjectAdapter`, `startDrag(event, targets, owners?)`, `endDrag`, `dragged`; types `Adapter`, `Transport`, `Midimap`, `Dragged` |
| `@littlevoid/midimap/lil-gui`   | `lilGuiAdapter(gui, name?)`; peer `lil-gui` 0.21                                                                                                               |
| `@littlevoid/midimap/tweakpane` | `tweakpaneAdapter(pane, name?)`; peer `tweakpane` 4; TypeScript: `@tweakpane/core` for Tweakpane's types                                                       |
| `@littlevoid/midimap/dialkit`   | `dialkitAdapter(panel, { unsaved? })`; peers `@littlevoid/little-dialkit` 0.2, `dialkit` 2.2                                                                   |
| `@littlevoid/midimap/vite`      | Vite plugin `midimap()`                                                                                                                                        |
| `@littlevoid/midimap/testing`   | `FakeXl3`: a device stand-in for tests and demos (`createMidimap({ midi: async () => xl3.access() })`)                                                         |

- `dragged()` returns what the current drag carries (`{ targets, owners }`, null without one), for an own drop zone:
  `zone.ondrop = (event) => { const items = dragged(); if (items) midimap.drop(items, u, v) }`

## Vite plugin

- Serves `midimap/` below the app's base in dev; emits it into the build.
- `midimap/worker.js`, `midimap/midimap.zip`: built into the package.
- `midimap/pyodide/`: the Pyodide runtime (13 MB) from the `pyodide` dependency.
- No CDN: the app loads nothing from another origin.
- Option `devices`: the shipped device folders `midimap.zip` keeps, `midimap({ devices: ['lcxl3'] })`; default all.
- An unknown device in `devices` throws at config time.
- Option `deviceFolder`: the app's device folders, from the Vite root; default `devices` where it exists.
  - `<folder>/<id>/` with `profile.tsv`, `driver.tsv`, an optional `driver.py`, as in TouchDesigner ([device folders](https://github.com/littlevoid-io/midimap/blob/main/docs/device.md#device-folders)).
  - Always packed, beside the shipped devices `devices` keeps; one of a shipped id wins.
  - A broken folder is left out: a warning in the Vite log, its error in the panel status.
  - A folder set that does not exist throws at config time.
- `createMidimap({ device })`: default `auto`, the first device whose MIDI ports are present, else `generic` (an empty panel).
  - Chosen at the first port scan and again after a device is plugged in or out.
  - `device: 'lcxl3'` (or an app device's id) uses that device; an unknown id rejects `midimap.ready`.
- Without Vite: serve those files at `midimap/` and pass `base` to `createMidimap`.

## Browser

- Chrome or Edge; Firefox not checked; no Safari (no Web MIDI).
- A secure context (`https:` or `localhost`) and the Web MIDI permission with SysEx.
- One panel per page: a second `mountPanel` throws.
- The panel renders in a shadow root; no Vue or Tailwind setup in the app.
- A watched adapter adds `<midimap-drag>` (outline and drag tab) to `<body>` and a document sheet for `[data-midimap-drag]`.
- A folder dragged onto the panel maps as one group per folder in it, the folder's own params included.
- Follow maps the active folder and the folders in it, one after another, as one auto group.
- little-dialkit: the panel's version menu and actions map too, on owner `<id>`, source `Versions` ([details](https://github.com/littlevoid-io/midimap/blob/main/docs/adapters.md#little-dialkit)).
- Edits when midimap switches versions or resets: `unsaved: 'discard' | 'save' | 'confirm'`; default `discard`, no prompt.
- The store keeps the map and presets in `localStorage` (key `midimap`; option `storage`).
- `midimap.save()` writes the current preset or the live state, as a project save in TouchDesigner.
