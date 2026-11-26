# Browser host

The mapper without TouchDesigner: `core` runs in Pyodide in a worker; Web MIDI, adapters, store and panel run on the page.

Status: built 2026-11-25; not checked with a real XL3 ([limits](#limits)). Plan: [PLAN.md](../PLAN.md#web-port). Decisions: [web-port.md](web-port.md). Package: [package.md](package.md).

## Parts

```mermaid
flowchart TD
  xl3[XL3] <-->|MIDI| midi[Web MIDI]
  midi <--> client[Page client]
  panel[Panel] <-->|protocol| client
  adapters[Adapters] <-->|values| client
  client -->|mirror| store[(Page store)]
  client <-->|postMessage| host[Python host]
```

- Page: `createMapper`, `Client`, `Midi`, adapters, `Targets`, store, `WorkerTransport`, the panel ([code](#code)).
- Worker: `Server`, `Runtime` (TypeScript) around `Bridge` and `Host` (Python in Pyodide).
- Page and worker pass JSON messages: `ToWorker`, `FromWorker` (`web/src/host/messages.ts`).
- Panel messages pass unchanged (`spec/protocol.json`).
- Each input kind wires one event to `core`, as the COMP callbacks do (`browser/inputs.py`).

## Ports

| Port | Python class | Runs in | Why |
|---|---|---|---|
| `Store` | `MemoryStore` | Worker; mirrored to the page store | Python holds the truth; the page persists it |
| `Files` | `MemoryFiles` | Worker; mirrored to the page store | Preset texts by file name |
| `History` | `MemoryHistory` | Worker | Steps are Python restore closures |
| `Targets`, `Owners` | `BrowserTargets` (`Registry`) | Worker copy of the adapters' params | Values live in the app's panel library |
| `Device` | `BrowserDevice` | Requests to the page; `Midi` opens the ports | No Web MIDI in workers |
| `Surface` | `BrowserSurface` | Messages to the page; `WorkerTransport`; frame ends of the runtime | The panel renders in the page |

- Host writes go to the page as `write`, then to the adapter of each target; they are not sent back.
- `Owners.current`: the active owner of the adapters.
- `Owners.open`: the worker posts `reveal`; the page calls `Adapter.open` of the adapter that has the owner.
- No 4 Hz poll: the host polls after the inputs `params`, `values`, `active`.

## Start

1. `createMapper(options)` starts the module worker `<base>worker.js`; once the store is hydrated, the client posts `start`.
2. `start` carries the config, the stored data, the params and the active owner; earlier messages follow it.
3. The worker fetches `mapper.zip` and loads Pyodide from `<base>pyodide/` in parallel; `base` defaults to `midimap/` ([run time](package.md#run-time)).
4. `bridgeOf` unpacks the zip to `/home/pyodide/mapper` and builds `Bridge(config)`.
5. Input `load`: `Host.load`, `connect`, `presets.start`; the device posts `scan`; an invalid map shows as the status.
6. The worker posts `ready` with `Times` (ms): `mapper.ready` resolves; a failed boot rejects it.
7. The page lists the Web MIDI port names (`Midi.scan`) and answers `scanned` with the request `id`.
8. The device posts `open` with a pair ([detection](device.md#port-detection)); `Midi.open` answers `opened`.
9. The worker posts `ports` with the pair open, `["", ""]` once closed: the event `ports`.
10. `mountPanel(element, mapper.transport)`: on `connect` the worker sends `bindings`, then `state`.

- Option `ports`: the pair set by the app; default `AUTOMATIC` (`["", ""]`): found by name.
- Ports set by the app open without a scan.
- No Web MIDI: `scanned` carries the note; it shows as the status.

- Measured 2026-11-25 on the demo, fake XL3: ready 2.3 s after navigation (Pyodide 1.27 s); reload 1.55 s.

## Clock

- Seconds since the epoch: `(performance.timeOrigin + performance.now()) / 1000`.
- Each input carries `now`; `Device.now` returns it. MIDI input carries `clockOf(event.timeStamp)`.
- `Device.later`: a timeout in the runtime; input `fire` with its `id` calls it.
- `Surface.frame`: output `frame`; the runtime answers with input `frame` one frame (1000/60 ms) later.
- At that input the core host sends `bindings`, `state` when they changed (`core/tells.py`).
- A failed input posts `error`; the host takes the next one.

## Store

| Key | Content |
|---|---|
| `map` | The map as tsv text, as TouchDesigner writes `Mapfile`; empty: a new map |
| `files` | Preset texts by file name: `<name>.map.tsv`, `<name>.values.tsv`, `_live.*` |
| `fields` | `page`, `layer`, `preset`, `mode` |

- Zustand vanilla store with `persist`; storage key `midimap` (option `key`), version 1.
- Writer: the Python host only, through `stored` messages (`Mirror.changes`); the worker reads it once, at `start`.
- Persists on each `stored` message: an input changed the map, a file or a field.
- The app reads `mapper.store` (`getState`, `subscribe`); `flags` are options, not stored.
- Other storage: a Zustand `StateStorage` as option `storage`; `start` waits for its hydration.

## Adapter contract

```ts
type Style = 'float' | 'int' | 'toggle' | 'momentary' | 'pulse' | 'menu'
interface Param { id: string; label: string; style: Style; low?: number; high?: number; options?: string[]; group?: string }
type Change = { kind: 'values'; targets: string[] } | { kind: 'params' } | { kind: 'active' }
interface Adapter {
  params(): Param[]                                  // panel order
  read(target: string): number
  write(target: string, value: number): void
  watch(changed: (change: Change) => void): () => void
  active(): string | null                            // the owner Follow maps
  open?(owner: string): void                         // shows the folder of owner
}
```

- Target `<owner>:<name>`; owner `<panel>` or `<panel>/<folder>`, folders joined by `/`.
- `mapper.add(adapter)` returns its removal; two params with one `id` throw.
- `ObjectAdapter` (`objects.ts`): a plain object, for demos and tests.
- `dialkitAdapter(panel)`, `lilGuiAdapter(gui, name?)`: `web/src/adapters/`; owners by folder titles or keys.
- Assigning: drag a row or folder of an adapter onto the panel; Follow on `active()`; `mapper.bind(targets, control)`.
- A press or focus in a folder makes it the active owner; so does a press on its handle.

## Adapter drags

- Hover a param row or folder header: a grip handle shows at its left edge.
- Handle: one `<midimap-grip>` per adapter in `<body>`, placed over the row; never inside the library's rows.
- Handle styles live in its shadow root.
- On the handle: `grab` cursor, outline around the row, or the folder header and its open body.
- A press on the handle starts the HTML drag (`startDrag`); the library never sees it.
- Alt held: the same outline and `grab` cursor over the whole row or folder; a press anywhere on it drags.
- Outline: attribute `data-midimap-drag` on the library element; a sheet adopted by the document styles it.
- Ghost: the outlined element (`setDragImage`), held at the grab point; the outline stays until the drag ends.
- A folder carries the targets Follow maps for its owner: its own params in panel order, not those of inner folders.
- A folder without params of its own shows no handle.
- The host binds several targets from the control hit on, to the controls of its kind (`Edits.place`).
- Several targets bind as single rows: no group, unlike an operator drop in TouchDesigner.
- A handle press that leaves the handle before the drag starts keeps it shown: Chrome starts no drag from a hidden source.
- Drop zone: the element of `mountPanel` (`WorkerTransport.mount`, `zone.ts`); no app code.
- Own rows: `startDrag(event, targets)`, `endDrag()`; own drop zones: `mapper.drag`, `point`, `drop` at (u, v).

## Demo and tests

- `npm run dev` in `web/`, then `http://localhost:5183/demo.html`: panel, plain-object targets, a little-dialkit panel, a lil-gui GUI, fake XL3.
- Targets list: rows and folder titles drag whole, with the outline and ghost of `marks.ts`.
- `?midi=web`: Web MIDI and the real device. Store key `midimap-demo`; `Clear storage and reload` empties it.
- Demo tabs share one fake XL3 (`FakeXl3.share`, a `BroadcastChannel`): each gets every identity answer.
- So a second demo tab shows the note of another host in both ([device](device.md#another-host)).
- Fake XL3 ports: the Windows names of one XL3, `MIDIOUT3`, `MIDIOUT4` included; only the DAW pair answers.
- The demo shows the ports in use under the status.
- `npm test`: vitest, also `tests/host` (client, MIDI, runtime, store, targets, fake XL3).
- `npm run test:python`: the mapper pytest suite in Pyodide under Node.
- `npm run test:bridge`: 9 of the 12 traces through the browser host in Node; not `device`, `fields`, `program`.
- A trace `reconnect` step unplugs and plugs the fake XL3 (`detect`).
- After the start, the page messages of each step must equal the trace exactly.
- `tests/test_mapper_browser.py`: the bridge on CPython. CI: job `pyodide` of `mapper.yml`.

## Code

| Path | Content |
|---|---|
| `browser/` | `Bridge` (`bridge.py`), `HANDLERS` (`inputs.py`), `BrowserDevice`, `BrowserTargets`, `BrowserSurface`, `Mirror` |
| `web/src/host/` | `createMapper` (`mapper.ts`), `Client`, `WorkerTransport` (`link.ts`), `DropZone` (`zone.ts`), `drags.ts`, `Midi`, store, `Targets`, `Adapter`, `ObjectAdapter`, messages |
| `web/src/adapters/` | `dialkitAdapter`, `lilGuiAdapter`, `RowListener` (`rows.ts`: drag starts, active folder, `folderTargets`), `Hover`, `Grip`, `Marks`, `ghost`, `Tracker` |
| `web/src/host/worker/` | `worker.ts`, `Server` (`serve.ts`), `Runtime` (`runtime.ts`), `bridgeOf` (`python.ts`) |
| `web/build/sources.ts` | Files of `mapper.zip` (`core`, `drivers`, `browser`, littlelib modules they import, `profiles/lcxl3.tsv`); `archive()` |
| `web/build/runtime.ts` | `runtimePlugin`: serves `midimap/` in dev, emits it on build; `pyodideFiles` |
| `web/build/vite.ts`, `web/build/repo.ts` | `midimap()` of the package; `repoRuntime()` of this repo's dev server ([package](package.md#run-time)) |
| `web/vite.config.ts` | Adds `repoRuntime()` on the dev server only: the panel build has none of it |
| `web/scripts/` | `pytest.ts` (`test:python`), `bridge.ts` and `bridge/` (`test:bridge`) |
| `web/demo.html`, `src/dev/demo/`, `src/dev/xl3.ts` | Demo page; fake XL3 (`FakeXl3`) |

## Limits

- Not verified: a real XL3 through Web MIDI (hand check by the owner).
- Production build of an app: checked with the fake XL3 in Chrome ([consumer check](package.md#consumer-check)).
- Not verified: browsers other than Chrome; `relative: true`.
- Web MIDI needs a secure context and SysEx permission; no Safari.
- Driver `lcxl3` only; ports found by name, checked on the Windows names only.
- No save trigger: the app calls `mapper.save()`.
