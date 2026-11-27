# Architecture

Layers, flows and data of midimap. Terms: [terms.md](terms.md). Code: [code.md](code.md), [code-hosts.md](code-hosts.md).

## Layers

```mermaid
flowchart TD
  device[Device] <-->|MIDI| host[Host]
  core[Core] -.->|rules| host
  host <-->|values| pars[(Targets)]
  host <-->|rows| map[(Map)]
  host -->|messages| panel[Panel page]
```

| Layer | Code | Owns |
|---|---|---|
| Core | `core/`, `drivers/` | Rows, value math, pages, presets, `Session`, host logic (`Host`); no TouchDesigner |
| TouchDesigner host | `midimap.py`, `comp/`, `base/`, `panel/`, `weblink/` | Ports on TouchDesigner, panel server ([ports.md](ports.md)) |
| Browser host | `browser/`, `web/src/host` | Ports in a Pyodide worker and on the page ([browser.md](browser.md)) |
| Page | `web/src` | Layout, geometry, gestures; receives state, sends intents ([web.md](web.md)) |

- Every host of `core` passes the cases of `spec/vectors/` and the traces of `spec/traces/` ([spec.md](spec.md)).
- The page talks to its host through one `Transport`: a WebSocket in TouchDesigner, `WorkerTransport` in the browser.
- Messages between page and host: [protocol.md](protocol.md).

## Flows

A control moves:

```mermaid
sequenceDiagram
  participant D as Device
  participant H as Host
  participant P as Target par
  participant G as Page
  D->>H: position
  H->>P: write value
  P-->>H: value changed
  H->>D: LEDs and text
  H->>G: state
```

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
- `core` and `drivers` import the standard library only; no TouchDesigner.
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
