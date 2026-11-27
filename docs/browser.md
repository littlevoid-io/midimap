# Browser host

midimap without TouchDesigner: `core` runs in Pyodide in a worker; Web MIDI, adapters, store and panel run on the page.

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

- Page: `createMidimap`, `Client`, `Midi`, adapters, `Targets`, store, `WorkerTransport`, the panel ([code](#code)).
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

1. `createMidimap(options)` starts the module worker `<base>worker.js`; once the store is hydrated, the client posts `start`.
2. `start` carries the config, the stored data, the params and the active owner; earlier messages follow it.
3. The worker fetches `midimap.zip` and loads Pyodide from `<base>pyodide/` in parallel; `base` defaults to `midimap/` ([run time](package.md#run-time)).
4. `bridgeOf` unpacks the zip (paths from `midimap/`) to `/home/pyodide/midimap`, puts it on `sys.path`, builds `Bridge(config)`.
5. Input `load`: `Host.load`, `connect`, `presets.start`; the device posts `scan`; an invalid map shows as the status.
6. The worker posts `ready` with `Times` (ms): `midimap.ready` resolves; a failed boot rejects it.
7. The page lists the Web MIDI port names (`Midi.scan`) and answers `scanned` with the request `id`.
8. The device posts `open` with a pair ([detection](device.md#port-detection)); `Midi.open` answers `opened`.
9. The worker posts `ports` with the pair open, `["", ""]` once closed: the event `ports`.
10. `mountPanel(element, midimap.transport)`: on `connect` the worker sends `bindings`, then `state`.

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
- The app reads `midimap.store` (`getState`, `subscribe`); `flags` are options, not stored.
- Other storage: a Zustand `StateStorage` as option `storage`; `start` waits for its hydration.

## Adapter contract

```ts
type Style = 'float' | 'int' | 'toggle' | 'momentary' | 'pulse' | 'menu'
interface Param { id: string; label: string; style: Style; low?: number; high?: number; options?: string[]; group?: string }
type Action = Pick<Param, 'id' | 'label' | 'group'> // a function of the panel; group: its source on the menu
type Change = { kind: 'values'; targets: string[] } | { kind: 'params' } | { kind: 'active' }
interface Adapter {
  params(): Param[]                                  // panel order
  actions?(): Action[]                               // write(id, 1) runs one; read(id) is 0
  read(target: string): number
  write(target: string, value: number): void
  watch(changed: (change: Change) => void): () => void
  active(): string | null                            // the owner Follow maps
  open?(owner: string): void                         // shows the folder of owner
}
```

- Target `<owner>:<name>`; owner `<panel>` or `<panel>/<folder>`, folders joined by `/`.
- `midimap.add(adapter)` returns its removal; two params with one `id` throw.
- `ObjectAdapter` (`objects.ts`): a plain object, for demos and tests.
- `dialkitAdapter(panel)`, `lilGuiAdapter(gui, name?)`, `tweakpaneAdapter(pane, name?)`: `web/src/adapters/`; owners by folder titles or keys.
- [Tweakpane](#tweakpane): folders and tab pages are owners; values through the binding's controller.
- [little-dialkit panel controls](#little-dialkit-panel-controls): version menu; actions save, save as, reset, previous, next.
- Actions go to the host as flagged pulses (`action: true`): on a button's menu, buttons only, not followed ([mapping](mapping.md#actions)).
- Assigning: drag a row or folder of an adapter onto the panel; Follow on `active()`; `midimap.bind(targets, control)`.
- A press or focus in a folder makes it the active owner; so does a press on its handle.

## Adapter drags

- Hover a param row or folder header: the tab of its drag handle shows at its edge.
- Hover area: the outline, the tab and the gap between them, also outside the panel (`Overlay.covers`).
- The cursor on its way from the row to the tab keeps the tab; it hides elsewhere and when the cursor leaves the page.
- While a mouse button is held the row stays: Chrome starts no drag from a tab hidden by the first move of a press.
- Overlay: one `<midimap-drag>` per adapter in `<body>` (`overlay.ts`); never inside the library's rows.
- Look of the panel: tokens of `styles.css` (ink-1, hair-2, glass, blur) carried in its shadow root.
- At rest: the tab alone, glass with a hairline edge, grip glyph `drag_indicator` as inline SVG.
- On the tab, with Alt, during a drag: a 2 px ink-1 outline, 2 px around the row, one shape with the tab.
- Corners: 6 px outside, 4 px at the foot of the tab (`frame.ts`).
- Tab placement: outside the left edge; past the viewport, outside the right edge; else inside the left edge.
- Tab: 18 px wide, at most 24 px tall, centred on the row or folder header, within the outline.
- Outline: cut to where the element shows (viewport and clipping ancestors); hidden when too little shows.
- A press on the tab starts the HTML drag (`startDrag`); the library never sees it.
- Alt held: outline, `grab` cursor over the whole row or folder; a press anywhere on it drags.
- Marks: attribute `data-midimap-drag` (`grab`, `ghost`) on the library element; a sheet adopted by the document.
- Ghost: the element with the outline (`setDragImage`), held at the grab point.
- A param row carries its target; it binds as a single row, no group.
- A folder (also the root) carries its owner and every folder below with params, in panel order of their first param.
- Each owner maps as a group of its own (`Groups.add`), as operators dropped at once in TouchDesigner.
- Groups lay out from the control hit on; each skips controls taken before; overflow goes to later pages.
- Follow maps the active owner, then every folder below with params, in the same order as a folder drag.
- Follow has one auto group, named by the active owner: the folders lay out one after another in it, no group each.
- The page's folders around an owner of params are owners too (`BrowserTargets.update`): the root can be followed.
- A folder without params in it or below shows no tab.
- Several targets bind from the control hit on, to the controls of their kind (`Edits.place`).
- Drop zone: the element of `mountPanel` (`WorkerTransport.mount`, `zone.ts`); no app code.
- Own rows: `startDrag(event, targets, owners)`, `endDrag()`, `dragged()` ([package](package.md#entries)).
- Own drop zones: `midimap.drag(items)`, `point`, `drop(items, u, v)`; `items` is `Dragged` (`targets`, `owners`).

## little-dialkit panel controls

- On the root owner `<id>`: `<id>:version.<key>`. Code: `dialkit/versions.ts`.
- The menu is a param after the panel's controls; the rest are actions (`Adapter.actions`), source `Versions`.

| Key | Kind | Does | API / DOM |
|---|---|---|---|
| `active` | menu over `versions.entries` (base first) | selects the version | `panel.versions.entries`, `active`, `select`; row `.little-version-button` |
| `save` | action | saves the edits into the version | `panel.actions.save`; action row button titled `Save (` |
| `saveAs` | action | saves as a new version | `panel.actions.saveAs`; titled `Save as new version` |
| `reset` | action | discards the edits, after asking | `panel.actions.reset`; titled `Reset` |
| `previous`, `next` | action | the version before or after, wrapping (keys `[`, `]`) | `versions.select`; no row |

- `dialkitAdapter(panel, { unsaved })`: edits on the selected version when midimap switches or resets (not the user's clicks).

| `unsaved` | `active`, `previous`, `next` | `reset` |
|---|---|---|
| `discard` (default) | `versions.discard()`, then the switch: no prompt | `versions.discard()`: no prompt (`actions.onReset` still wins) |
| `save` | `actions.save()` (calls `onSave`), then the switch | `actions.reset()`: asks |
| `confirm` | `versions.select`: the panel's prompt | `actions.reset()`: asks |

- `discard` makes two undo steps (discard, switch); the panel's own Discard in its prompt makes one.
- A new, removed or renamed version changes the menu's options: a `params` change (`DialStore` commit, `kit.subscribe`).
- Rows: the version button and the three action buttons; a press on an action holds it, as a pulse row.
- The toolbar and the action row around them drag the five actions: they land on buttons.
- `previous`, `next`: from that toolbar tab, a root drag, a button's menu or `midimap.bind`; Follow skips actions.
- A press in the toolbar makes the root active.
- DOM: not part of little-dialkit's API (0.2.0); the action buttons are found by their `title`.

## Tweakpane

- Tested against Tweakpane 4.0.5; `@tweakpane/core` 2.0.5 for its types only.
- Params: sliders `float` (`int` on a whole step, minimum and origin), lists `menu`, booleans `toggle`, buttons `pulse`.
- Left out: numbers without `min` and `max`, strings, colours, points, monitors, blades of `addBlade`.
- Owners: `<name>/<folder or page title>/...`; a tab adds no level, each page is one.
- Target: `<owner>:<key>` of a binding, `<owner>:<title>` of a button.
- `open`: expands the folders around the owner, selects its pages.
- Drag of a page: from its tab button; outline and ghost: the whole tab.
- Changes: polled once per frame, as lil-gui; Tweakpane has no event for added blades.
- Write: `controller.value.setRawValue(value, { last: false })`: step, range, bound object, `change` handlers, redraw.
- Read: the bound object (`controller.value.binding.target`): finds values the app sets.

| Need | Route | How public |
|---|---|---|
| Blades, folders, pages | `children`, `pages`, `title`, `instanceof` of Tweakpane's exports | Public API |
| Range, options, key, label | `min`, `max`, `options`, `key`, `label` | Public API |
| Booleans, monitors | `exportState().binding` (`value`, `readonly`) | Public API |
| Bound value | `controller.value` | `@hidden`; typed by `@tweakpane/core`, the plugin layer |
| Folder header, page tab, button | `controller.view.buttonElement`, `itemController.view.element`, `buttonController.view.buttonElement` | `@hidden`; typed |
| Step of a slider | `controller.value.value_.constraint` (`stepOf`) | Private; pinned by a test |

## Button presses

- A press on a pulse row (lil-gui function, Tweakpane button, DialKit action) holds it until pointerup, pointercancel or blur.
- While held, the adapter reads the pulse as 1 (`Tracker.hold`): a button bound to it lights.
- A short click still lights it for the flash ([device](device.md#pulse-lights)).
- A press with Alt drags; it holds nothing.

## Demo and tests

- `npm run dev` in `web/`, then `http://localhost:5183/demo.html`: panel, plain-object targets, a little-dialkit panel, a lil-gui GUI, a Tweakpane pane, fake XL3.
- Targets list: rows and folder titles drag whole; outline and tab show under the cursor (`handles.ts`, on `Hover`).
- `?midi=web`: Web MIDI and the real device. Store key `midimap-demo`; `Clear storage and reload` empties it.
- Demo tabs share one fake XL3 (`FakeXl3.share`, a `BroadcastChannel`): each gets every identity answer.
- So a second demo tab shows the note of another host in both ([device](device.md#another-host)).
- Fake XL3 ports: the Windows names of one XL3, `MIDIOUT3`, `MIDIOUT4` included; only the DAW pair answers.
- The demo shows the ports in use under the status.
- `npm test`: vitest, also `tests/host` (client, MIDI, runtime, store, targets, fake XL3).
- `npm run test:python`: the midimap pytest suite in Pyodide under Node.
- `npm run test:bridge`: 11 of the 14 traces through the browser host in Node; not `device`, `fields`, `program`.
- A trace `reconnect` step unplugs and plugs the fake XL3 (`detect`).
- After the start, the page messages of each step must equal the trace exactly.
- `tests/test_browser.py`: the bridge on CPython. CI: job `pyodide` of `midimap.yml`.

## Code

| Path | Content |
|---|---|
| `browser/` | `Bridge` (`bridge.py`), `HANDLERS` (`inputs.py`), `BrowserDevice`, `BrowserTargets`, `BrowserSurface`, `Mirror` |
| `web/src/host/` | `createMidimap` (`midimap.ts`), `Client`, `WorkerTransport` (`link.ts`), `DropZone` (`zone.ts`), `drags.ts`, `Midi`, store, `Targets`, `Adapter`, `ObjectAdapter`, messages |
| `web/src/adapters/` | `dialkitAdapter` (`Versions`: the version menu and actions), `lilGuiAdapter`, `tweakpaneAdapter` (`tweakpane/blades.ts`: tree, params; `tweakpane/values.ts`: read, write), `RowListener` (`rows.ts`: drag starts, active folder, `folderOwners`), `Hover`, `Overlay`, `frame`, `Marks`, `holdPresses`, `Tracker` |
| `web/src/host/worker/` | `worker.ts`, `Server` (`serve.ts`), `Runtime` (`runtime.ts`), `bridgeOf` (`python.ts`) |
| `web/build/sources.ts` | Files of `midimap.zip`: `core`, `drivers`, `browser`, `profiles/lcxl3.tsv`; imports not followed; `archive()` |
| `web/build/runtime.ts` | `runtimePlugin`: serves `midimap/` in dev, emits it on build; `pyodideFiles` |
| `web/build/vite.ts`, `web/build/repo.ts` | `midimap()` of the package; `repoRuntime()` of this repo's dev server ([package](package.md#run-time)) |
| `web/vite.config.ts` | Adds `repoRuntime()` on the dev server only: the panel build has none of it |
| `web/scripts/` | `pytest.ts` (`test:python`), `bridge.ts` and `bridge/` (`test:bridge`) |
| `web/demo.html`, `src/dev/demo/`, `src/dev/xl3.ts` | Demo page (Tweakpane pane: `demo/tweakpane.ts`); fake XL3 (`FakeXl3`) |

## Limits

- Not verified: a real XL3 through Web MIDI (hand check by the owner).
- Production build of an app: checked with the fake XL3 in Chrome ([consumer check](package.md#consumer-check)).
- Not verified: browsers other than Chrome; `relative: true`.
- Web MIDI needs a secure context and SysEx permission; no Safari.
- Driver `lcxl3` only; ports found by name, checked on the Windows names only.
- No save trigger: the app calls `midimap.save()`.
