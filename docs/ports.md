# Ports

What `core` needs of its host (`core/ports.py`, `storage.py`, `device.py`, `surface.py`). Plan: [PLAN.md](../PLAN.md#core-ports-shared-step-1-of-the-web-port).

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
| `Owners` | `key(owner)`, `owner(key)` | Owner path and back; None when gone or inside the mapper |
| `Owners` | `offers(owner)` | Pars a control can drive, by target, dialog order |
| `Owners` | `present(owner)` | Targets of every par, also those not offered |
| `Owners` | `inside(handle)`, `order(handle)` | Par of the mapper; dialog sort key (`Order`) |
| `Owners` | `drivable(owner)`, `own(handle)` | A control can drive a par of it; action par name of the mapper |
| `Owners` | `open(handles)` | Opens the parameter dialog of each owner once |
| `Files` | `names()` | File names of the preset folder |
| `Files` | `read(name)`, `write(name, texts)` | `Texts`: map and values text, None for no file |
| `Files` | `remove(name)`, `move(name, new)` | Each `Files` call may raise `OSError` |
| `History` | `record(name, restore)` | Undo calls `restore(True)`, redo `restore(False)` |
| `History` | `live()` | False after an extension reload: old steps do nothing |
| `Device` | `ready`, `current()` | Feedback goes out; the `Driver` in use |
| `Device` | `relative()`, `floors()`, `status()` | Relative encoders; LED floors; status text |
| `Device` | `send(messages)` | Device bytes |
| `Surface` | `bound(pages, page)`, `shown(cells)` | Bindings table and controls; the state table |
| `Surface` | `send(message)`, `sendPanel(message)` | To every page; to the panel page alone |

- `Ports` (`core/ports.py`): the seven ports, as `Host(ports)` takes them.

## Implementations

| Port | TouchDesigner (`comp/`) | Memory (`core/`) |
|---|---|---|
| `Store` | `store.ParStore`: `table_map`, pars `Page`, `Pages`, `Layer`, `Preset` | `memory.MemoryStore` |
| `Targets` | `targets.ParTargets`: below `Root` | `registry.Registry` |
| `Owners` | `owners.NetworkOwners`: network editor, `offered` | `registry.Registry` |
| `Files` | `files.FolderFiles`: `Presetfolder`, atomic writes | `memory.MemoryFiles` |
| `History` | `undo.UndoStack`: `ui.undo` blocks | `memory.MemoryHistory` (`undo`, `redo`) |
| `Device` | `device.Device`: `midiout`, `Status`, LED pars | `memory.MemoryDevice` (`sent`) |
| `Surface` | `surface.CompSurface`: tables, page `Controls`, `PanelExt.Link` | `memory.MemorySurface` |

- `Registry` holds `Owner` and `Parameter` objects; tests set `driven`, `offered`, `selected`.
- `core/texts.py`: preset texts on `Files` (`parsedPreset`, `renamePreset`, `renamePresets`).

## Seams

- `Host(ports)` builds the parts on `Mapping`: `Edits(mapping)`, `Presets(mapping, files, apply, flush)`.
- `Mapping.found` holds the handles by target; `Mapping.targets` is the `Targets` port.
- `Host.poll` passes `Store.selected` to `Mapping.poll`.
- `Mapping.paged` sets `Pages` and `Page`; `CompSurface._report` sets `Unbound`, `Followedoperator`, `opexec_targets`.
- `Undo` checks `History.live()` before applying a step.
- `writes.applied(results, found, targets, act)` writes through `Targets`.
- State and bindings messages come from `Host.cells` and `Host.table`, not from tables.
- `CompSurface` tells the pages at the first fill of each table by a new host, also without a change.

## Files by step

Step: `stays` = TouchDesigner side; `2A`, `2B`, `3` moved into `core` ([PLAN](../PLAN.md#core-ports-shared-step-1-of-the-web-port)).

| Files | Step | Seam |
|---|---|---|
| `core/editing`, `groups`, `joins` (`Joins`) | 2A, done | `Mapping`, `Targets`, `Owners` |
| `core/paging`, `pinning` | 2A, done | `Mapping` (`Store` through it) |
| `core/presetplans`, `library`, `folder`, `recalls` | 2B, done | `Mapping`, `Store.preset`, `Files` |
| `core/captures`, `presetmarks` | 2B, done | `Mapping.found`, `Targets`, `Store.flag` |
| `core/host`, `feedback`, `writes`, `clips` (was `comp/binder`, `hardware`, `clipboard`) | 3, done | All seven ports |
| `core/messages`, `requests`, `presetrequests`, `hints`, `notes` (were in `panel/`) | 3, done | `Host`, `Store.selected`, `Owners` |
| `core/drops`, `drags` (were `panel/drops`, `drags`, `dialogs`) | 3, done | `Dropped`, `Owners.drivable`, `own`, `open` |
| `comp/store`, `targets`, `owners`, `files`, `undo`, `device`, `surface`, `tables` | stays | The TouchDesigner ports |
| `comp/binder`, `controls`, `driver`, `ports` | stays | Builds `Host`; MIDI operators, page `Controls` |
| `comp/pars`, `panelpars`, `pagepars`, `help` | stays | Custom pars of the COMP |
| `panel/panel`, `view`, `size`, `place`, `stall`, `mouse`, `drops` | stays | `webrender`, window, pointer, drag items |
| `panel/access`, `share`, `qr`, `rebuild`, `keys` | stays | Web server, key, QR, page build |
| `panel/*_callbacks`, `*exec_*`, `datexec_state` | stays | Callbacks of the panel COMP |

- Callbacks call extension methods only: none moves, the toxes reference them.
