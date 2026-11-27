# Architecture

Layers, flows and data of midimap. Setup: [README](../README.md). Terms: [terms.md](terms.md). Code map: [code.md](code.md).

## Layers

```mermaid
flowchart TD
  device[Device] <-->|MIDI| host[Host]
  core[Core] -.->|rules| host
  host <-->|values| pars[(Target pars)]
  host <-->|rows| map[(Map file)]
  host -->|tables| panel[Panel]
  panel <-->|WebSocket| page[Page]
```

| Layer | Code | Owns |
|---|---|---|
| Core | `core/`, `drivers/` | Rows, value math, pages, `Session`, host logic (`Host`); no TouchDesigner |
| Host | `midimap.py`, `comp/`, `base/` | Ports on TouchDesigner: target pars, undo stack, MIDI ports; wires events to `Host` |
| Browser host | `browser/`, `web/src/host` | Ports in a Pyodide worker and on the page: adapters, Web MIDI, store ([browser.md](browser.md)) |
| Panel | `panel/`, `weblink/` | Page server, web link, selection, key check |
| Page | `web/` | Layout, geometry, gestures; receives state, sends intents |

- `spec/vectors/` and `spec/traces/` hold the cases and event traces every host of Core must pass.
- The page talks to its host through one `Transport` ([web.md](web.md)); the browser host brings its own (`WorkerTransport`).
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
  participant V as Panel
  participant H as Host
  participant M as Map file
  G->>V: edit
  V->>H: plan
  H->>M: undo step, new rows
  H->>H: bind
  H->>G: bindings, then state
```

- `state`: the page shown, with values; sent at the end of a frame when it changed ([ports](ports.md#seams)).
- `bindings`: every page, without values; sent at the end of a frame when the bindings table changed.
- An edit is a `Plan` (map before and after) without side effects.
- An applied plan writes `table_map` and binds at once; `datexec_tables` then loads nothing.
- `Undo.commit` applies a plan as one step of the TouchDesigner undo stack.

## Where data lives

| Data | Owner | Saved |
|---|---|---|
| Map rows: groups, pins, pages, curves, ranges | `table_map` | `Mapfile` tsv |
| Profile | `table_profile`, or a table on `in_profile` | `Profile` tsv |
| Driver settings | `Driver`, or a table on `in_driver` | toe |
| Parameter values | The target pars | With the target; midimap stores none |
| Auto group | `Followed` | Memory |
| Copied rows and values | `Clipboard` | Memory; kept across recalls |
| Pickup, physical positions | `Session` | Memory; faders and buttons kept across `Load` |
| Presets, live state | `Presets` (`core/presetplans.py`) | `<name>.map.tsv`, `<name>.values.tsv`, `_live.*` in `Presetfolder` |
| Page, layer, current preset, mode | `Page`, `Layer`, `Preset`, `Panelmode` of `midimap` (`ParStore`) | toe |
| Selection | `Selected` of `panel` | toe |
| Undo steps | TouchDesigner undo stack | Memory; map rows, auto group; `values`, `preset`, `removed` of a `Plan` |

## Network

```
table_profile, in_profile ── switch_profile ─┐
in_driver ───────────────────────────────────┼─ datexec_tables ── MidimapExt.Changed ── MidimapExt.Load
table_map ───────────────────────────────────┘   (not for table_map holding the rows bound: an edit binds at once)
execute_devices ── MidimapExt.Reconnect ── Host.reconnect ── Host.start (0.5 s after the last change)
midiin ── midiin_callbacks ── MidimapExt.Receive ── Host.receive ── targets; preset fields changed ── Host.sendState
parexec_midimap (control, setup pars) ── MidimapExt.Flush / Bind / Load / Relight ── midiout
parexec_midimap (store and panel fields, Actions) ── fields.changed / Host.act
parexec_midimap (Presetfolder) ── MidimapExt.StartPresets ── Presets.start
execute_save (project pre-save) ── MidimapExt.Save ── Host.save
opexec_targets (target owners) ── MidimapExt.Bind
lfo_poll ── chopexec_poll ── MidimapExt.Poll ── Host.poll ── Mapping.poll ── Host.bind; Joins.check ── Undo.commit
                                                 Marks.stale ── Host.flush; preset fields changed ── Host.sendState
MidimapExt.Flush / Bind ── table_state, table_bindings (shown only)
Host.flush / bind / sendState ── Tells.ask ── end of frame (run endFrame) ── bindings, state ── PanelExt.Link ── page
panel webserver (page welcomed) ── Tells.publish
```

## Constraints

- One standard for TouchDesigner and web: tsv formats, `spec/protocol.json`, `spec/vectors/`, `spec/traces/`.
- The parameter owns the value; nothing is added to target COMPs.
- midimap reads no operator outside its network; outside data enters through inputs.
- `core` and `drivers` import no TouchDesigner.
- No edit depends on a modifier key.
- No bridge process; no per-frame Python in TouchDesigner (the poll runs 4 times a second).
- Page messages: at most one `state` and one `bindings` per host frame (`core/tells.py`).
- The panel server is local by default and needs the key of the midimap COMP (`Panelkey`) while `Panelkeyrequired` is on.
