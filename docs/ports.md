# Ports

What `core` needs of its host (`core/ports.py`). Plan: [PLAN.md](../PLAN.md#core-ports-shared-step-1-of-the-web-port).

```mermaid
flowchart TD
    rules["`core` rules: `Mapping`, plans, `Undo`"] --> ports[five ports]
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
| `Store` | `flag(name)` | `Followclosegaps`, `Followselection`, `Builtinpars`, `Changemarks` |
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
| `Files` | `names()` | File names of the preset folder |
| `Files` | `read(name)`, `write(name, texts)` | `Texts`: map and values text, None for no file |
| `Files` | `remove(name)`, `move(name, new)` | Each `Files` call may raise `OSError` |
| `History` | `record(name, restore)` | Undo calls `restore(True)`, redo `restore(False)` |
| `History` | `live()` | False after an extension reload: old steps do nothing |

## Implementations

| Port | TouchDesigner (`comp/`) | Memory (`core/`) |
|---|---|---|
| `Store` | `store.ParStore`: `table_map`, pars `Page`, `Pages`, `Layer`, `Preset` | `memory.MemoryStore` |
| `Targets` | `targets.ParTargets`: below `Root` | `registry.Registry` |
| `Owners` | `owners.NetworkOwners`: network editor, `offered` | `registry.Registry` |
| `Files` | `files.FolderFiles`: `Presetfolder`, atomic writes | `memory.MemoryFiles` |
| `History` | `undo.UndoStack`: `ui.undo` blocks | `memory.MemoryHistory` (`undo`, `redo`) |

- `Registry` holds `Owner` and `Parameter` objects; tests set `driven`, `offered`, `selected`.
- `core/texts.py`: preset texts on `Files` (`parsedPreset`, `renamePreset`, `renamePresets`).

## Seams for later steps

- Parts take `Mapping` (and `Files`), never the COMP: `Edits(mapping)`, `Presets(mapping, files, apply, flush)`.
- `Mapping.found` holds the handles by target; `Mapping.targets` is the `Targets` port.
- `Mapping.poll(selected)` takes the selected names; `MapperExt.Poll` reads them.
- `Mapping.paged` sets `Pages` and `Page`; `Binder._report` sets `Unbound`, `Followedoperator`, `opexec_targets`.
- `Undo` checks `History.live()` before applying a step.
- `writes.applied(results, found, targets, act)` writes through `Targets`.

## Remaining files

Step: `stays` = TouchDesigner side; `2A`, `2B`, `3` move into `core` ([PLAN](../PLAN.md#core-ports-shared-step-1-of-the-web-port)).

| Files | Step | Seam |
|---|---|---|
| `core/editing`, `groups`, `joins` (`Joins`) | 2A, done | `Mapping`, `Targets`, `Owners` |
| `core/paging`, `pinning` | 2A, done | `Mapping` (`Store` through it) |
| `core/presetplans` (was `comp/presets`), `library`, `folder` | 2B, moved | `Mapping`, `Store.preset`, `Files` |
| `core/recalls` | 2B, moved | `Mapping`, `Files` |
| `core/captures`, `presetmarks` (was `comp/marks`) | 2B, moved | `Mapping.found`, `Targets`, `Store.flag` |
| `comp/clipboard`, `writes` | 3 | `Mapping`, `Targets` |
| `comp/binder` (live path: `Apply`, `Drive`, `Flush`, `Poll`) | 3 | `Mapping`, `Targets`, `Hardware` |
| `panel/edits`, `presets`, `clipboard`, `notes`, `pins`, `sorts`, `restores`, `messages` | 3 | `MapperExt` members, `Owners.key` |
| `panel/drops`, `dialogs` | 3 | `td` drop items, `Owners`, `Mapping.found` |
| `comp/store`, `targets`, `owners`, `files`, `undo`, `tables` | stays | The TouchDesigner ports |
| `comp/controls`, `hardware`, `device`, `driver`, `ports` | stays | MIDI operators, page `Controls` |
| `comp/pars`, `panelpars`, `pagepars`, `help` | stays | Custom pars of the COMP |
| `panel/panel`, `view`, `size`, `place`, `stall`, `mouse`, `drags` | stays | `webrender`, window, pointer |
| `panel/access`, `share`, `qr`, `rebuild`, `keys` | stays | Web server, QR, page build |
| `panel/*_callbacks`, `*exec_*`, `datexec_state` | stays | Callbacks of the panel COMP |

- The part of `comp/binder` that builds the parts and the ports stays.
- Callbacks call extension methods only: none moves, the toxes reference them.
