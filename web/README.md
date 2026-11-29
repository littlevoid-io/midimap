# @littlevoid/midimap

Map the knobs, faders and buttons of a MIDI controller to the params of a web app by dragging them onto a panel, then shape the map there: ranges, curves, pages, layers, presets and LED feedback.

## How it fits together

- **Host** (`createMidimap()`): talks to the controller over Web MIDI and runs the mapping core in a worker.
- **Core**: the Python code of the [TouchDesigner host](https://github.com/littlevoid-io/midimap), run with Pyodide.
- **Adapters**: make the params of a GUI library, or of your own code, draggable onto the panel.
- **Panel** (`mountPanel()`): shows the controller and edits the map.
- **Vite plugin** (`midimap()`): serves the worker, the core and Pyodide from the app's origin.

## Setup

Requires Node 20.19 or 22.12+, Chrome or Edge, and `https:` or `localhost`.

1. `npm i @littlevoid/midimap`
2. Add the Vite plugin:
   ```ts
   import { defineConfig } from 'vite';
   import { midimap } from '@littlevoid/midimap/vite';
   export default defineConfig({ plugins: [midimap()] });
   ```
3. Create the host, add an adapter, mount the panel:
   ```ts
   import GUI from 'lil-gui';
   import { createMidimap, mountPanel } from '@littlevoid/midimap';
   import { lilGuiAdapter } from '@littlevoid/midimap/lil-gui';

   const gui = new GUI({ title: 'camera' });
   gui.add({ speed: 1 }, 'speed', 0, 4, 0.01);

   const midimap = createMidimap();
   midimap.add(lilGuiAdapter(gui));
   mountPanel(document.getElementById('panel')!, midimap.transport);
   ```
4. Allow MIDI access in the browser.
5. Drag a row or folder of the GUI onto the panel, or bind in code: `midimap.bind(['camera:speed'], 'k1')`.
6. Call `midimap.save()` when the app should keep the current preset.

Example app: [examples/web-vite](https://github.com/littlevoid-io/midimap/tree/main/examples/web-vite).

## Adapters

| Import | Adapter | Peer |
|---|---|---|
| `@littlevoid/midimap/lil-gui` | `lilGuiAdapter(gui, name?)` | `lil-gui` |
| `@littlevoid/midimap/tweakpane` | `tweakpaneAdapter(pane, name?)` | `tweakpane` |
| `@littlevoid/midimap/dialkit` | `dialkitAdapter(panel, { unsaved? })` | `dialkit`, `@littlevoid/little-dialkit` |
| `@littlevoid/midimap` | `new ObjectAdapter(name, fields)` | None: params of your own code |

Params without a GUI:

```ts
const params = new ObjectAdapter('app', {
  speed: { style: 'float', low: 0, high: 10, value: 1 },
  'look/flash': { style: 'pulse', value: 0 },
});
midimap.add(params); // then read params.fields.speed.value
```

Another GUI library: implement [`Adapter`](https://github.com/littlevoid-io/midimap/blob/main/web/src/host/adapter.ts).

## Devices

- The connected controller is picked automatically; `createMidimap({ device })` names one.
- Your own controller: a folder `devices/<id>/` in the app, written by an agent with [new-device.md](https://github.com/littlevoid-io/midimap/blob/main/docs/agents/new-device.md).

## Docs

- [Midimap in a web app](https://github.com/littlevoid-io/midimap/blob/main/docs/browser.md): how it works, adapters, own devices, gotchas
- [All docs](https://github.com/littlevoid-io/midimap/blob/main/docs/README.md): mapping, layers, presets, devices
