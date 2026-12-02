# Architecture

Midimap is one Python core that holds every rule, run by two hosts: TouchDesigner loads it as modules, a browser runs the same files in Pyodide. The core knows nothing about either; it reaches the outside through seven ports the host fills in. The panel is a web page that draws what the host tells it and sends back what the user wants.

Detailed figures: [data-flow.html](data-flow.html). Hosts: [TouchDesigner](touchdesigner-host.md), [browser](browser-host.md). Page: [panel-page.md](panel-page.md).

## Principles

- One core, nothing ported: value math, pages, layers, presets, edits and device protocol live in `core/` only.
- `core`, `drivers` and `devices` import the standard library only, so they run anywhere Python runs.
- Shared cases in `spec/` bind both hosts: vectors, event traces, the message schema ([tests](development.md)).
- A device is data: a folder of tables. A `driver.py` only covers what a table cannot express.
- The page sends intents; the host decides every edit. Page and host must match in protocol version.
- The parameter owns its value: Midimap keeps no copy and adds nothing to target COMPs.
- Map and presets are text files, written only when their text changes.
- An edit is a `Plan` (map before and after) without side effects; `Undo.commit` applies it as one undo step.

Left out on purpose:

- Smoothing or interpolation: value math runs once per MIDI event.
- Per-frame Python in TouchDesigner: a poll runs 4 times a second, everything else is event driven.
- A bridge process between host and device or page.
- Aliases or migration code for renamed pars, files or targets.

## Layers

| Layer | Code | Owns |
|---|---|---|
| Core | `core/`, `drivers/`, `devices/` | Rows, value math, pages, presets, `Session`, the `Host` |
| TouchDesigner host | `td/` | The ports on TouchDesigner, the panel server |
| Browser host | `browser/`, `web/src/host` | The ports in a Pyodide worker and on the page |
| Page | `web/src` | Layout, geometry, gestures |

The page talks to its host through one `Transport`: a WebSocket in TouchDesigner, `WorkerTransport` in the browser.

## Flows

TouchDesigner: the `Host` decides; the operators around it only move data.

![TouchDesigner host](diagrams/touchdesigner-host.svg)

Browser: the same `Host` in a worker, everything else on the page. Every arrow across the boundary is a `postMessage`.

![Browser host](diagrams/browser-host.svg)

An edit on the page: the page sends the edit, the host commits an undo step with the new rows, binds, then sends `bindings` and `state`.

- `state` is the page shown, with values; `bindings` is every page, without values.
- Both go out at the end of a host frame, at most once each, only when changed (`core/tells.py`).
- Device feedback goes out after each change, only what changed (`core/feedback.py`).

## Where data lives

| Data | Owner | Saved |
|---|---|---|
| Map rows: groups, pins, pages, layers, curves, ranges | `table_map` | `Mapfile` tsv |
| Profile, driver settings | `Profile`, `Driver`, or tables on the inputs | Device folder; toe |
| Parameter values | The target pars | With the target |
| Presets, live state | `Presets` | Two tsv files each in `Presetfolder` |
| Page, layer, current preset, mode, selection | Pars (`ParStore`) | toe |
| Pickup, auto group, clipboard, undo steps | `Session`, `Followed`, `Clipboard`, the undo stack | Memory |

- The browser host keeps the same data in a persisted page store ([browser](../browser.md)).
- Midimap reads no operator outside its network but its targets; other data enters through inputs.

## Host ports

The seven ports are protocols in `core/ports.py`, `storage.py`, `device.py` and `surface.py`; `Host(ports)` takes them. To add a host, implement these.

| Port | For | TouchDesigner (`td/comp/`) | Memory (`core/`) |
|---|---|---|---|
| `Store` | Map table, page, layer, preset, flags | `ParStore` | `MemoryStore` |
| `Targets` | Find, read, write pars | `ParTargets` | `Registry` |
| `Owners` | Operators and what they offer | `NetworkOwners` | `Registry` |
| `Files` | Preset texts | `FolderFiles` | `MemoryFiles` |
| `History` | Undo steps | `UndoStack` | `MemoryHistory` |
| `Device` | Ports, bytes, status, clock, delays | `Device` | `MemoryDevice` |
| `Surface` | Tables, page messages, frame end | `CompSurface` | `MemorySurface` |

- Tests and the browser host use the memory ports; the browser mirrors them to the page.
- A par or operator handle is opaque to `core`: it only passes back what a port returned.
- `core` never tests a handle for truth: a TouchDesigner par is truthy and equal by its value.
- `History.live()` is false after an extension reload: `Undo` then applies no old step.

## Write path

```mermaid
flowchart TD
  page[Page cell] --> ses[Session]
  dev[Device] --> ses
  ses --> apply[Apply]
  other[Reset, recall, paste] --> apply
  apply --> par[Target pars]
```

- `Host.apply(results)` is the one place that writes target pars, in par units.
- It writes targets of the current map only; missing and driven targets are skipped and returned.
- `Host.apply` makes no undo step for values; actions go through `Undo.commit`.
- Control input (`input`, `drive`) runs through `Gestures` ([gestures.py](../../src/midimap/core/gestures.py)): with `Undovalues` on, its value changes are one undo step per gesture.
- Page input (`drive`) goes through `Session.drive` like device input, without pickup: value math stays in `core`.
