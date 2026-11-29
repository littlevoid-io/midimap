# Midimap in a web app

Midimap runs in the browser without TouchDesigner: you plug in a controller, drag the sliders of your GUI onto the Midimap panel, and the knobs drive your app. Under the hood it is the same Python core as in TouchDesigner, run by Pyodide in a worker; the page talks to the controller over Web MIDI and keeps the map and presets in browser storage. Adapters are the bridge to your app: one per GUI library, or a plain object for params of your own.

Setup: [web/README.md](../web/README.md). Internals: [dev/browser-host.md](dev/browser-host.md).

## What you can do

- Map a lil-gui, Tweakpane or DialKit panel without touching its code: add its adapter, then drag.
- Map values that have no GUI: describe them as a plain object (`ObjectAdapter`).
- Let Follow map whichever folder you are working in, as it follows the selected operator in TouchDesigner.
- Bind from code, for a default map: `midimap.bind(targets, control)`.
- Ship your own controller with the app, as a device folder.
- Build and demo without hardware: `FakeXl3` from `@littlevoid/midimap/testing`.

Mapping, layers and presets work as in TouchDesigner: [mapping](mapping.md), [layers](layers.md), [presets](presets.md).

## How it works

1. `createMidimap()` starts the worker; `midimap.ready` resolves once the core runs, and rejects on a failed boot.
2. The page asks for Web MIDI, scans the ports and picks the first known device that is plugged in ([rule](device.md)).
3. Each adapter you `add` lists its params; they become the targets of the map.
4. `mountPanel(element, midimap.transport)` draws the panel; the same element is the drop zone.
5. A knob turn goes page, worker, page: the core computes the value and the adapter writes it into your GUI.
6. Map edits and preset files land in the store, `localStorage` unless you pass another.

The Vite plugin `midimap()` serves the worker, the core and Pyodide from your own origin, below Vite's `base`.

## Entry points

| To | Start at |
|---|---|
| Create the host, see every option and method | [web/src/host/midimap.ts](../web/src/host/midimap.ts) |
| Configure the plugin (shipped devices, device folder) | [web/build/vite.ts](../web/build/vite.ts) |
| Use a GUI library | `lilGuiAdapter`, `tweakpaneAdapter`, `dialkitAdapter` in [web/src/adapters/](../web/src/adapters) |
| Expose own values | `ObjectAdapter`: [objects.ts](../web/src/host/objects.ts) |
| Write an adapter | The `Adapter` contract: [adapter.ts](../web/src/host/adapter.ts) |
| See it all in one app | [examples/web-vite](../examples/web-vite) |

## Adapters

An adapter tells Midimap which params exist, reads and writes their values, and reports changes. That is all it takes to make a GUI draggable onto the panel.

- A target is `<owner>:<name>`; the owner is a panel or one of its folders, joined by `/`.
- Hover a row or a folder header: a drag tab appears at its edge. With Alt, the whole row drags.
- A row binds one control. A folder binds as groups, one per folder with params, laid out from the control you drop on.
- A press or focus in a folder makes it the active owner; Follow maps it and every folder below.
- Functions of a GUI (a lil-gui function, a Tweakpane button, a DialKit action) bind to buttons only ([actions](layers.md#button-menu)).
- While you hold such a button in the GUI, the device button bound to it lights.
- To write your own, start from [objects.ts](../web/src/host/objects.ts); for drag tabs on a library's rows, from [lilgui.ts](../web/src/adapters/lilgui.ts).
- Own rows and drop zones: `startDrag`, `endDrag`, `dragged`, `midimap.drop` ([drags.ts](../web/src/host/drags.ts)).

Per library:

- Tweakpane: numbers without `min` and `max`, strings, colours, points, monitors and `addBlade` blades are left out.
- Tweakpane: each folder and tab page is an owner; a TypeScript app also installs `@tweakpane/core`.
- DialKit: the version controls map too, as `<id>:version.<key>` (select, save, save as, reset, previous, next).
- DialKit: `dialkitAdapter(panel, { unsaved })` decides what a version switch from the controller does with unsaved edits.

## Own devices

- Put a folder `devices/<id>/` in the Vite root: `profile.tsv`, `driver.tsv`, optional `driver.py` ([formats](formats.md), [device folders](device.md#device-folders)).
- Same id as a shipped device: yours wins. A broken folder is left out and the shipped one stays in use.
- Add a controller with an agent: [agents/new-device.md](agents/new-device.md).

## Gotchas

- Web MIDI needs `https:` or `localhost`, and the SysEx permission: Chrome and Edge, not Safari.
- Without Web MIDI or a device the panel still loads; the status line says why.
- Nothing saves presets for you: call `midimap.save()` when the app should keep the current preset or live state.
- `midimap.store` is for reading; only the host writes it.
- Two copies of `lil-gui`, `tweakpane` or `dialkit` in the bundle break the adapters: list them in Vite's `resolve.dedupe`.
- Two params with one `id` throw on `midimap.add`.
- The adapters lean on internals of Tweakpane (checked with 4.0.5) and little-dialkit (0.2.0): a library update can break them.
- Another server than Vite: serve `.wasm` as `application/wasm` and `.mjs` as JavaScript; `file://` fails.
- The host is ready about 2.3 s after navigation; Pyodide adds about 13 MB (5.4 MB with brotli).
- Port names are checked on Windows only; a real XL3 in the browser is not yet verified.
