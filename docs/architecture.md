# Architecture

Layers, flows and data of midimap. Terms: [terms.md](terms.md). Code: [code.md](code.md), [code-hosts.md](code-hosts.md). Detailed figures: [data-flow.html](data-flow.html).

## Layers

| Layer | Code | Owns |
|---|---|---|
| Core | `core/`, `drivers/`, `devices/` | Rows, value math, pages, presets, `Session`, host logic (`Host`); no TouchDesigner |
| TouchDesigner host | `td/`: `midimap.py`, `comp/`, `base/`, `panel/`, `weblink/` | Ports on TouchDesigner, panel server ([ports.md](ports.md)) |
| Browser host | `browser/`, `web/src/host` | Ports in a Pyodide worker and on the page ([browser.md](browser.md)) |
| Page | `web/src` | Layout, geometry, gestures; receives state, sends intents ([web.md](web.md)) |

- Every host of `core` passes the cases of `spec/vectors/` and the traces of `spec/traces/` ([spec.md](spec.md)).
- The page talks to its host through one `Transport`: a WebSocket in TouchDesigner, `WorkerTransport` in the browser.
- Messages between page and host: [protocol.md](protocol.md).

## Flows

TouchDesigner host: the `Host` decides; the operators around it only move data.

![TouchDesigner host](diagrams/touchdesigner-host.svg)

- Device feedback goes out after each change, only what changed (`core/feedback.py`).
- The panel page is the same file in the Web Render TOP and in a browser.

Browser host: the same `Host` in a Pyodide worker; everything else on the page.

![Browser host](diagrams/browser-host.svg)

- Every arrow across the worker boundary is a `postMessage`.
- Assigning: a dragged row or folder, Follow on the active folder, `midimap.bind`.
- Only the Python host writes the page store; the worker reads it once, at `start`.

One source: the spec feeds core and panel; each host runs both.

![One source for both hosts](diagrams/one-source.svg)

- `spec/generate.py` writes the tables into `core/spec.py`; the panel types come from `spec/protocol.json`.
- CI also replays the traces through the browser host and fails on a stale generated file.

Build: one panel component, two shells.

![One panel, two shells](diagrams/build.svg)

- The Vite plugin `midimap()` serves and emits the worker, `midimap.zip` and Pyodide.
- Adapters are subpath exports; their panel library is an optional peer.

The map is edited on the page:

```mermaid
sequenceDiagram
  participant G as Page
  participant H as Host
  participant M as Map
  G->>H: edit
  H->>M: undo step, new rows
  H->>H: bind
  H->>G: bindings, then state
```

- `state`: the page shown, with values; sent at the end of a frame when it changed ([ports](ports.md#seams)).
- `bindings`: every page, without values; sent at the end of a frame when the bindings table changed.
- An edit is a `Plan` (map before and after) without side effects.
- An applied plan writes `table_map` and binds at once; `datexec_tables` then loads nothing.
- `Undo.commit` applies a plan as one step of the host's undo stack.

## Where data lives

| Data | Owner | Saved |
|---|---|---|
| Map rows: groups, pins, pages, layers, curves, ranges | `table_map` | `Mapfile` tsv |
| Profile | `table_profile`, or a table on `in_profile` | `Profile` tsv |
| Driver settings | `Driver`, or a table on `in_driver` | toe |
| Parameter values | The target pars | With the target; midimap stores none |
| Auto group | `Followed` | Memory |
| Copied rows and values | `Clipboard` | Memory; kept across recalls |
| Pickup, physical positions | `Session` | Memory; faders and buttons kept across `Load` |
| Presets, live state | `Presets` (`core/presetplans.py`) | `<name>.map.tsv`, `<name>.values.tsv`, `_live.*` in `Presetfolder` |
| Page, layer, current preset, mode | `Page`, `Layer`, `Preset`, `Panelmode` (`ParStore`) | toe |
| Selection | `Selected` of `panel` | toe |
| Undo steps | TouchDesigner undo stack | Memory: map rows, auto group; `values`, `preset`, `removed` of a `Plan` |

- Browser host: the same data in a persisted page store ([browser.md](browser.md#store)).
- TouchDesigner save details: [saving.md](saving.md).

## Constraints

- One standard for both hosts: tsv formats, `spec/protocol.json`, `spec/vectors/`, `spec/traces/`.
- The parameter owns the value; nothing is added to target COMPs.
- midimap reads no operator outside its network; outside data enters through inputs.
- `core`, `drivers` and `devices` import the standard library only; no TouchDesigner.
- No edit depends on a modifier key.
- No bridge process; no per-frame Python in TouchDesigner (the poll runs 4 times a second).
- Page messages: at most one `state` and one `bindings` per host frame (`core/tells.py`).
- The panel server is local by default and needs `Panelkey` while `Panelkeyrequired` is on.

## Design decisions

- Python `core` is the one reference; the browser runs the same files in Pyodide, nothing is ported.
- Rejected: a rewrite in another language, Python-to-JS transpilers, a TypeScript core in TouchDesigner.
- The panel is one Vue component with two shells: `panel.html` (TouchDesigner) and `mountPanel` (web apps).
- Browser storage: a Zustand vanilla store with `persist`; undo stays in Python.
- Web delivery: one npm package with a Vite plugin; Pyodide comes from npm, never committed.
- On the web, presets are midimap's own; panel libraries such as little-dialkit are targets.
- Two hosts on one device: a status note; the last sender still sets the device.
- Standalone tox: the Python package as a zip in the COMP's VFS, loaded by an importer ([export.md](export.md)).
