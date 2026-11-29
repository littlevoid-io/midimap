# @littlevoid/midimap

Map the controls of a MIDI controller to the params of a web app, and edit the map on a panel: ranges, curves, pages, layers, presets and LED feedback.

## Architecture

- **Host** (`createMidimap()`): talks to the controller over Web MIDI and runs the mapping core in a worker.
- **Core**: the Python code of the [TouchDesigner host](https://github.com/littlevoid-io/midimap), run with Pyodide.
- **Adapters**: connect the host to params, of a GUI library or of your code.
- **Panel** (`mountPanel()`): shows the controller and edits the map.
- **Vite plugin** (`midimap()`): serves the worker, the core and Pyodide from the app's origin.

## Principles

- A param is a target `<owner>:<name>`; the owner is a GUI or one of its folders.
- Drag a param or a folder onto the panel to map it; Follow maps the folder in use.
- The map and the presets are data: kept in the browser, written by `midimap.save()`.
- A device is a folder of tables: the shipped ones, or your own in `devices/<id>/`.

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

Example app: [examples/web-vite](https://github.com/littlevoid-io/midimap/tree/main/examples/web-vite).

## GUI adapters

| Import | Adapter | Peer |
|---|---|---|
| `@littlevoid/midimap/lil-gui` | `lilGuiAdapter(gui, name?)` | `lil-gui` |
| `@littlevoid/midimap/tweakpane` | `tweakpaneAdapter(pane, name?)` | `tweakpane` |
| `@littlevoid/midimap/dialkit` | `dialkitAdapter(panel, { unsaved? })` | `dialkit`, `@littlevoid/little-dialkit` |

## Params from code

```ts
import { createMidimap, ObjectAdapter } from '@littlevoid/midimap';

const params = new ObjectAdapter('app', {
  speed: { style: 'float', low: 0, high: 10, value: 1 },
  'look/mode': { style: 'menu', options: ['Soft', 'Hard'], value: 0 },
  'look/flash': { style: 'pulse', value: 0 },
});
midimap.add(params);
midimap.bind([params.target('speed')], 'k1');

params.watch((change) => { /* 'values': read params.fields[path].value */ });
params.set('speed', 2); // the app changes a value
```

- Key: `<folder>/<key>`; target: `<panel>/<folder>:<key>`.
- Styles: `float`, `int`, `toggle`, `momentary`, `pulse`, `menu`.
- Drag from your own elements: `startDrag(event, targets, owners)`, `endDrag()`.

## Custom adapter

Implement `Adapter` and pass it to `midimap.add`:

| Member | Returns or does |
|---|---|
| `params()` | The params in panel order: `id` (`<owner>:<name>`), `label`, `style`, range or `options` |
| `read(target)` | The value in the units of its style |
| `write(target, value)` | Sets the value; a pulse fires above 0 |
| `watch(changed)` | Reports `values`, `params` and `active` changes; returns its removal |
| `active()` | The owner the user works in, or `null` |
| `actions?()`, `open?(owner)` | Functions for buttons; shows the folder of a binding |

- Contract: [`src/host/adapter.ts`](https://github.com/littlevoid-io/midimap/blob/main/web/src/host/adapter.ts).
- Smallest implementation: [`src/host/objects.ts`](https://github.com/littlevoid-io/midimap/blob/main/web/src/host/objects.ts).
- With drag tabs on a library's rows: [`src/adapters/lilgui.ts`](https://github.com/littlevoid-io/midimap/blob/main/web/src/adapters/lilgui.ts).

## Devices

- `createMidimap({ device })`: a device id; default `auto` picks the connected device.
- `flags: { Autoreconnect }`: search again while the device is not connected, 1 s to 30 s apart; default on.
- `midimap({ devices: ['lcxl3'] })`: the shipped devices to pack; default all.
- `midimap({ deviceFolder })`: your device folders; default `devices`.
- Add a device: [new-device.md](https://github.com/littlevoid-io/midimap/blob/main/docs/new-device.md).

## Docs

- [Browser host](https://github.com/littlevoid-io/midimap/blob/main/docs/browser.md): options, storage, device folders
- [Adapters](https://github.com/littlevoid-io/midimap/blob/main/docs/adapters.md): contract, drags, per-library details
- [Package](https://github.com/littlevoid-io/midimap/blob/main/docs/package.md): entries, build, local development
