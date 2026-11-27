# Browser host

midimap without TouchDesigner: `core` runs in Pyodide in a worker; Web MIDI, adapters, store and panel run on the page. Package: [package.md](package.md). Adapters: [adapters.md](adapters.md).

## Parts

```mermaid
flowchart TD
  device[Controller] <-->|MIDI| midi[Web MIDI]
  midi <--> client[Page client]
  panel[Panel] <-->|protocol| client
  adapters[Adapters] <-->|values| client
  client -->|mirror| store[(Page store)]
  client <-->|postMessage| host[Python host]
```

- Page: `createMidimap`, `Client`, `Midi`, adapters, `Targets`, store, `WorkerTransport`, the panel.
- Worker: `Server`, `Runtime` (TypeScript) around `Bridge` and `Host` (Python in Pyodide).
- Page and worker pass JSON messages: `ToWorker`, `FromWorker` (`web/src/host/messages.ts`).
- Panel messages pass unchanged (`spec/protocol.json`).
- Each input kind wires one event to `core`, as the COMP callbacks do (`browser/inputs.py`).
- Code: [code-hosts.md](code-hosts.md#browser-host).

## Ports

| Port | Python class | Runs in | Why |
|---|---|---|---|
| `Store` | `MemoryStore` | Worker; mirrored to the page store | Python holds the truth; the page persists it |
| `Files` | `MemoryFiles` | Worker; mirrored to the page store | Preset texts by file name |
| `History` | `MemoryHistory` | Worker | Steps are Python restore closures |
| `Targets`, `Owners` | `BrowserTargets` (`Registry`) | Worker copy of the adapters' params | Values live in the app's panel library |
| `Device` | `BrowserDevice` | Requests to the page; `Midi` opens the ports | No Web MIDI in workers |
| `Surface` | `BrowserSurface` | Messages to the page; frame ends of the runtime | The panel renders in the page |

- Host writes go to the page as `write`, then to the adapter of each target; they are not sent back.
- `Owners.current`: the active owner of the adapters. `Owners.open`: the page calls `Adapter.open`.
- No 4 Hz poll: the host polls after the inputs `params`, `values`, `active`.

## Start

1. `createMidimap(options)` starts the module worker `<base>worker.js`; once the store is hydrated, the client posts `start`.
2. `start` carries the config, the stored data, the params and the active owner.
3. The worker fetches `midimap.zip` and loads Pyodide from `<base>pyodide/` in parallel ([run time](package.md#run-time)).
4. `bridgeOf` unpacks the zip to `/home/pyodide/midimap`, puts it on `sys.path`, builds `Bridge(config)`.
5. Input `load`: `Host.load`, `connect`, `presets.start`; an invalid map shows as the status.
6. The worker posts `ready` with `Times` (ms): `midimap.ready` resolves; a failed boot rejects it.
7. The device asks the page to scan (`Midi.scan`) and open a pair ([detection](device.md#port-detection)).
8. The worker posts `ports` with the pair open, `["", ""]` once closed: the event `ports`.
9. `mountPanel(element, midimap.transport)`: on `connect` the worker sends `bindings`, then `state`.

- Option `ports`: the pair set by the app, opened without a scan; default `AUTOMATIC` (`["", ""]`).
- Option `device`: a device folder in `midimap.zip` (`lcxl3`); default the first shipped.
- A device not shipped: `Bridge` raises, `midimap.ready` rejects.
- No Web MIDI: the note shows as the status.
- Ready about 2.3 s after navigation, of which Pyodide takes about 1.3 s; a reload about 1.6 s.

## Clock

- Seconds since the epoch: `(performance.timeOrigin + performance.now()) / 1000`.
- Each input carries `now`; `Device.now` returns it. MIDI input carries `clockOf(event.timeStamp)`.
- `Device.later`: a timeout in the runtime; input `fire` with its `id` calls it.
- `Surface.frame`: the runtime answers with input `frame` one frame (1000/60 ms) later.
- At that input the host sends `bindings`, `state` when they changed (`core/tells.py`).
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
- The app reads `midimap.store` (`getState`, `subscribe`); `flags` are options, not stored.
- Other storage: a Zustand `StateStorage` as option `storage`; `start` waits for its hydration.

## Performance

- `receive` at 1 kHz: p99 about 60 µs; a flush per frame about 1.3 ms, so the session runs in a worker.
- Runtime about 13 MB (5.4 MB brotli); the Python zip about 136 KB ([build](package.md#build)).
- `file://` fails: a server is needed, with `application/wasm` for `.wasm` and a JS type for `.mjs`.

## Limits

- Devices: those of `midimap.zip`; a device of tables only runs on the generic driver.
- Ports found by name, checked on the Windows names only.
- Web MIDI needs a secure context and SysEx permission; Chrome and Edge; no Safari.
- Not verified: the browser host with a real XL3, other browsers, `relative: true`.
- No save trigger: the app calls `midimap.save()`.
- One panel per page: the state modules of `web/src` are singletons.
