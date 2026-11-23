# Architecture

Layers, flows and data of the surface. Setup: [README](../README.md). Phases: [PLAN](../PLAN.md). Code map: [code.md](code.md).

## Layers

```mermaid
flowchart TD
  device[Device] <-->|MIDI| host[Host]
  core[Core] -.->|rules| host
  host <-->|values| pars[(Target pars)]
  host <-->|rows| map[(Map file)]
  host -->|tables| view[View]
  view <-->|WebSocket| page[Page]
```

| Layer | Code | Owns |
|---|---|---|
| Core | `core/`, `drivers/` | Rows, value math, pages, `Session`; no TouchDesigner |
| Host | `surface.py`, `comp/` | The map, target pars, undo, the device |
| View | `view/` | Page server, selection, key check |
| Page | `web/` | Layout, geometry, gestures; receives state, sends intents |

- The planned web host mirrors Core in TypeScript, checked against `spec/vectors.json`.
- Only `web/src/state/host.ts` talks to the host; a browser host replaces it.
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
  participant V as View
  participant H as Host
  participant M as Map file
  G->>V: edit
  V->>H: plan
  H->>M: undo step, new rows
  H->>H: bind
  H->>G: bindings, then state
```

- `state`: the page shown, with values; sent on every `Flush`.
- `bindings`: every page, without values; sent on every `Bind`.
- An edit is a `Plan` (map before and after) without side effects.
- An applied plan writes `table_map` and binds at once; `datexec_tables` then loads nothing.
- `Undo.commit` applies a plan as one step of the TouchDesigner undo stack.

## Where data lives

| Data | Owner | Saved |
|---|---|---|
| Map rows: groups, pins, pages, curves, ranges | `table_map` | `Mapfile` tsv |
| Profile | `table_profile`, or a table on `in_profile` | `Profile` tsv |
| Driver settings | `Driver`, or a table on `in_driver` | toe |
| Parameter values | The target pars | With the target; the surface stores none |
| Auto group | `Followed` | Memory |
| Pickup, physical positions | `Session` | Memory; faders and buttons kept across `Load` |
| Page shown, selection | `Page` of `surface`, `Selected` of `view` | toe |
| Undo steps | TouchDesigner undo stack | Memory; map rows and auto group only |

## Network

```
table_profile, in_profile ── switch_profile ─┐
in_driver ───────────────────────────────────┼─ datexec_tables ── SurfaceExt.Changed ── SurfaceExt.Load
table_map ───────────────────────────────────┘   (not for table_map holding the rows bound: an edit binds at once)
execute_devices ── SurfaceExt.Reconnect ── Device.reconnect ── SurfaceExt.Load (30 frames later)
midiin ── midiin_callbacks ── SurfaceExt.Receive ── SurfaceExt.Apply ── targets; preset fields changed ── ViewExt.Send
parexec_surface (control pars, setup pars) ── SurfaceExt.Flush / Bind ── midiout
opexec_targets (target owners) ── SurfaceExt.Bind
lfo_poll ── chopexec_poll ── SurfaceExt.Poll ── Mapping.poll ── SurfaceExt.Bind; Joins.check ── Undo.commit
                                                 Marks.stale ── SurfaceExt.Flush; preset fields changed ── ViewExt.Send
SurfaceExt.Flush ── table_state ── view (in_state ── datexec_state ── ViewExt.Send ── webserver ── page)
SurfaceExt.Bind ── table_bindings ── view (in_bindings ── datexec_state ── ViewExt.Publish ── webserver ── page)
```

## Constraints

- One standard for TouchDesigner and web: tsv formats, `spec/protocol.json`, `spec/vectors.json`.
- The parameter owns the value; nothing is added to target COMPs.
- The surface reads no operator outside its network; outside data enters through inputs.
- `core` and `drivers` import no TouchDesigner.
- No edit depends on a modifier key.
- No bridge process; no per-frame Python (the poll runs 4 times a second).
- The map server is local by default and needs the key of the surface (`Mapkey`) while `Mapkeyed` is on.
