# Ports

What `core` needs of its host (`core/ports.py`, `storage.py`, `device.py`, `surface.py`). Record: [history](history.md#core-ports-shared-step-1-of-the-web-port).

```mermaid
flowchart TD
    rules["core `Host`: parts, live path, messages"] --> ports[seven ports]
    ports --> td["TouchDesigner ports in `comp/`"]
    ports --> memory[in-memory ports]
    memory --> tests[pytest, Pyodide]
    memory --> browser[browser host]
```

## Rules

- A handle of a par or an operator is opaque to `core`: it passes back what a port returned.
- `core` never tests a handle for truth: a TouchDesigner par is truthy and equal by its value.
- Operator handles compare with `==` (same operator); par handles are not compared.
- Targets are named `<owner path>:<par>`; groups by `<owner path>`.
- Bulk calls (`find`, `names`) evaluate the root once per call.
- `core` imports the stdlib, `core` and `drivers` only.

## Methods

| Port | Method | Returns |
|---|---|---|
| `Store` | `page`, `pages`, `layer`, `preset` | Properties with setters; `page`, `layer` not limited |
| `Store` | `cells()`, `fill(cells)` | The map table: header and one line per row |
| `Store` | `mode`, `selected` | Properties with setters: `Panelmode`, `Selected` of the panel |
| `Store` | `flag(name)` | `Followclosegaps`, `Followselection`, `Builtinpars`, `Changemarks`, `Panel*` toggles |
| `Targets` | `find(names)` | Handle per found name |
| `Targets` | `valid(handle)` | False once the par is gone |
| `Targets` | `names(handles)` | Current name per handle (rename, move); None when gone |
| `Targets` | `describe(name, handle)` | `Param`; None for a par without a number |
| `Targets` | `read`, `write`, `writable` | Value in par units; `write` False for a driven par |
| `Owners` | `current()` | The operator Follow follows; None without one |
| `Owners` | `key(owner)`, `owner(key)` | Owner path and back; None when gone or inside the midimap COMP |
| `Owners` | `offers(owner)` | Pars a control can drive, by target, dialog order |
| `Owners` | `present(owner)` | Targets of every par, also those not offered |
| `Owners` | `inside(handle)`, `order(handle)` | Par of the midimap COMP; dialog sort key (`Order`) |
| `Owners` | `drivable(owner)`, `own(handle)` | A control can drive a par of it; action par name of the midimap COMP |
| `Owners` | `open(handles)` | Opens the parameter dialog of each owner once |
| `Files` | `names()` | File names of the preset folder |
| `Files` | `read(name)`, `write(name, texts)` | `Texts`: map and values text, None for no file |
| `Files` | `remove(name)`, `move(name, new)` | Each `Files` call may raise `OSError` |
| `History` | `record(name, restore)` | Undo calls `restore(True)`, redo `restore(False)` |
| `History` | `live()` | False after an extension reload: old steps do nothing |
| `Device` | `current()`, `relative()`, `floors()` | The `Driver` in use; relative encoders; LED floors |
| `Device` | `send(messages)` | Device bytes, sent while the ports are open |
| `Device` | `chosen()`, `scan(then)` | Ports set by hand (`Pair`); `then(inputs, outputs)` with the port names seen |
| `Device` | `open(ports, then)`, `close()` | Opens the pair `ports`, then `then(connected)`; closes them |
| `Device` | `show(status)` | Shows the status text (TouchDesigner: `Status`) |
| `Device` | `later(seconds, call)`, `now()` | One delayed call; the host clock in seconds |
| `Surface` | `bound(pages, page)`, `shown(cells)` | Bindings table and controls; the state table |
| `Surface` | `send(message)`, `sendPanel(message)` | To every page; to the panel page alone |
| `Surface` | `frame(call)` | `call` at the end of the host frame, also while paused |

- `Ports` (`core/ports.py`): the seven ports, as `Host(ports)` takes them.

## Implementations

| Port | TouchDesigner (`comp/`) | Memory (`core/`) | Browser (`browser/`, [browser.md](browser.md#ports)) |
|---|---|---|---|
| `Store` | `store.ParStore`: `table_map`, pars `Page`, `Pages`, `Layer`, `Preset` | `memory.MemoryStore` | `MemoryStore`, mirrored to the page store (`mirror.Mirror`) |
| `Targets` | `targets.ParTargets`: below `Root` | `registry.Registry` | `targets.BrowserTargets`: params of the page adapters |
| `Owners` | `owners.NetworkOwners`: network editor, `offered` | `registry.Registry` | `targets.BrowserTargets`: active owner of the adapters |
| `Files` | `files.FolderFiles`: `Presetfolder`, atomic writes | `memory.MemoryFiles` | `MemoryFiles`, mirrored to the page store |
| `History` | `undo.UndoStack`: `ui.undo` blocks | `memory.MemoryHistory` (`undo`, `redo`) | `MemoryHistory` |
| `Device` | `device.Device`: `Inport`, `Outport`, `sysinfo` port lists, `table_device`, `midiout`, `Status`, `Inportused`, `Outportused`, LED pars, frame delays, `absTime.seconds` | `memory.MemoryDevice` (`inputs`, `outputs`, `ports`, `tried`, `sent`, `status`) on `clock.Clock` | `device.BrowserDevice`: `scan` and `open` requests to Web MIDI on the page, `ports` to the page, runtime timers |
| `Surface` | `surface.CompSurface`: tables, page `Controls`, `PanelExt.Link`, `run(endFrame=True)` | `memorysurface.MemorySurface` (`end`) | `surface.BrowserSurface`: messages to the page, runtime frames |

- `Registry` holds `Owner` and `Parameter` objects; tests set `driven`, `offered`, `selected`.
- `BrowserTargets` is a `Registry`: `Owners.open` only records the owners (open).
- `core/texts.py`: preset texts on `Files` (`parsedPreset`, `renamePreset`, `renamePresets`).

## Seams

- `Host(ports)` builds the parts on `Mapping`: `Edits(mapping)`, `Presets(mapping, files, apply, flush)`.
- `Mapping.found` holds the handles by target; `Mapping.targets` is the `Targets` port.
- `Host.poll` passes `Store.selected` to `Mapping.poll`.
- `Live` holds `Connection` (readiness, status) and `Feedback`; both use the `Device` port only.
- `Host.receive(message, time)`: `time` is `Device.now` when the message arrived.
- A store field the host program changed goes to `fields.changed(host, name)`.
- `Mapping.paged` sets `Pages` and `Page`; `CompSurface._report` sets `Unbound`, `Followedoperator`, `opexec_targets`.
- `Undo` checks `History.live()` before applying a step.
- `writes.applied(results, found, targets, act)` writes through `Targets`.
- State and bindings messages come from `Host.cells` and `Host.table`, not from tables.
- `Tells` (`core/tells.py`) sends them at the end of the frame, at most once each.
- `bindings`: when `Host.table` changed since the last one sent.
- `state`: when the message differs from the last one sent, or `Host.sendState` asked.
- `Tells.publish`: a page connected; both are sent, also unchanged.
- A host reports only what `core` cannot see: fields (`fields.changed`), a connected page, a save (`Host.save`).

## Files by step

Step: `stays` = TouchDesigner side; `2A`, `2B`, `3` moved into `core` ([history](history.md#core-ports-shared-step-1-of-the-web-port)); `H` = host logic moved 2026-11-25.

| Files | Step | Seam |
|---|---|---|
| `core/editing`, `groups`, `joins` (`Joins`) | 2A, done | `Mapping`, `Targets`, `Owners` |
| `core/paging`, `pinning` | 2A, done | `Mapping` (`Store` through it) |
| `core/presetplans`, `library`, `folder`, `recalls` | 2B, done | `Mapping`, `Store.preset`, `Files` |
| `core/captures`, `presetmarks` | 2B, done | `Mapping.found`, `Targets`, `Store.flag` |
| `core/host`, `feedback`, `writes`, `clips` (was `comp/binder`, `hardware`, `clipboard`) | 3, done | All seven ports |
| `core/messages`, `requests`, `presetrequests`, `hints`, `notes` (were in `panel/`) | 3, done | `Host`, `Store.selected`, `Owners` |
| `core/drops`, `drags` (were `panel/drops`, `drags`, `dialogs`) | 3, done | `Dropped`, `Owners.drivable`, `own`, `open` |
| `core/live`, `connection`, `fields`, `clock` (were in `comp/device`, `midimap`, `parexec_midimap`) | H, done | `Device`, `Store` |
| `comp/store`, `targets`, `owners`, `files`, `undo`, `device`, `surface`, `tables` | stays | The TouchDesigner ports |
| `comp/binder`, `controls`, `driver`, `ports` | stays | Builds `Host`; MIDI operators, page `Controls` |
| `comp/pars`, `panelpars`, `pagepars`, `help` | stays | Custom pars of the COMP |
| `panel/panel`, `view`, `size`, `place`, `stall`, `mouse`, `drops` | stays | `webrender`, window, pointer, drag items |
| `panel/access`, `share`, `qr`, `rebuild`, `keys` | stays | Web server, key, QR, page build |
| `panel/*_callbacks`, `*exec_*` | stays | Callbacks of the panel COMP |

- Callbacks call extension methods only: none moves, the toxes reference them.
