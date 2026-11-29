# Browser host

The browser host runs the same Python core as TouchDesigner, inside a Pyodide web worker. The page around it does what a worker cannot: Web MIDI, the app's GUI params, storage and the panel. The npm package `@littlevoid/midimap` ships all of it, plus a Vite plugin that serves the worker's files.

See also: using it ([browser.md](../browser.md)), the big picture ([architecture.md](architecture.md)), publishing ([release.md](release.md)).

## How it works

- Page side, [web/src/host/](../../web/src/host): `createMidimap`, Web MIDI, adapters, the store, the transport for the panel.
- Worker side, [web/src/host/worker/](../../web/src/host/worker): Pyodide, running [src/midimap/browser/](../../src/midimap/browser) around the core.
- The two exchange plain JSON ([messages.ts](../../web/src/host/messages.ts)); panel messages pass through unchanged.
- Why a worker: a flush per frame costs about 1.3 ms, too much for the app's main thread.
- Python holds the truth. The page only mirrors it into the store, to persist it.

## Ports

The core talks to its host through ports ([host ports](architecture.md#host-ports)). Here each one lives where the browser allows it:

| Port | Lives in | Why |
|---|---|---|
| Store, files, history | The worker, in memory | Map, presets and undo steps are Python state; the page saves a copy |
| Targets, owners | The worker, as a copy of the adapters' params | The real values live in the app's GUI library |
| Device | Requests to the page | Workers have no Web MIDI |
| Surface | Messages to the page | The panel renders there |

- A value Midimap writes goes to the page, then into the adapter. It is not echoed back.
- Nothing polls the app: the page tells the worker when params, values or the active folder change.

## Start

1. `createMidimap` starts the worker and waits for the store to load from storage.
2. The page posts `start`: config, stored data, the params and the active owner.
3. The worker loads Pyodide and `midimap.zip` in parallel, unpacks the zip and builds the Python host.
4. The host loads the device, the map and the presets; `midimap.ready` resolves.
5. `mountPanel` connects; the worker answers with `welcome`, `bindings`, `state`.

- With device `auto`, the host first asks the page to scan the MIDI ports.
- Until the scan answers, every other input is held and then runs in order.
- So `ready` can resolve before the panel gets its first message.
- A failed input posts `error`; the host carries on with the next one.
- Time comes from the page: each input carries `now`, and timers are timeouts that call back as inputs.

## The package

- Entry points and what stays external: [web/build/entries.ts](../../web/build/entries.ts), `exports` of [web/package.json](../../web/package.json).
- `npm run library` builds `web/dist/` (not in git): the browser entries, `worker.js`, `midimap.zip`, the Vite plugin, types.
- `midimap.zip` holds the Python core, cut from a fresh wheel by the rule in [sources.ts](../../web/build/sources.ts). So the build needs `uv`.
- The dev server and the tests pack the source tree by the same rule; a test compares both zips.
- The panel bundles its own Vue and CSS and lives in a shadow root: the app needs no Vue and no CSS import.
- GUI libraries (`lil-gui`, `tweakpane`, `dialkit`) are optional peers: adapters must use the app's own classes.
- `pyodide` is a dependency, never bundled: the plugin serves its files beside `worker.js`.

## At run time

- The worker is loaded by URL from `midimap/` below the page; the app's bundler never sees it.
- The Vite plugin `midimap()` ([vite.ts](../../web/build/vite.ts)) serves that folder in dev and emits it on build.
- Shipped devices are chosen by repacking the zip once; the app's device folders are added to it.
- App device folders sit beside the package in the zip, not among the shipped devices.
- Reason: the catalog imports shipped devices at start, so one broken app folder would stop the host.

## Local development

- The example app resolves the package to `web/` (a workspace link): run `npm run library` in `web/` first.
- An app outside the repo: `npm link` in `web/`, `npm run library:watch`, then `npm link @littlevoid/midimap` in the app.
- Link again after every `npm install` in the app.

## Gotchas

- Two copies of a GUI library break the adapters' `instanceof`: list the peers in the app's `resolve.dedupe`.
- One panel per page: the panel's state modules are singletons.
- The zip is byte-identical on every platform (LF checkout, sorted entries, fixed time); keep it that way.
