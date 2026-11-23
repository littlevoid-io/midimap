# Saving

Status: the save callback (`execute_save`, 2026-11-22) and the key as a par of the surface (2026-11-23) are built; the rest of the design is dropped (2026-11-23). Plan: [PLAN](../PLAN.md#tox-changes). Inventory: state of 2026-11-22.

What a project save writes, and which data changes `surface.tox`.

## Summary

- A project save writes the current preset: `<Preset>.map.tsv` and `<Preset>.values.tsv`.
- In the live state it writes `_live.map.tsv` and `_live.values.tsv`; no preset is created.
- Callback: `onProjectPreSave` of a new Execute DAT `execute_save` inside `surface`.
- Tox saves (`savetoxes`, `COMP.save`) run no surface code for now.
- Goal: a map edit causes no save of `surface.tox`; a save on purpose stores no key.
- The extension writes 9 kinds of data into `surface` that differ between two saves.
- Tested 2026-11-23: those writes do not set `COMP.dirty`, so they stay as they are.
- The key is `Mapkey` of `surface`: stored in its parent (the toe), cleared before a save of `surface.tox`.

## Where data lives

- Parent: the toe or tox holding `surface`; with `reloadcustom` off its par values win on load.
- A tox save also writes the COMP's own pars and every child, so each row below reaches `surface.tox`.

| Data | Written by | Stored in | Surface tox today | Planned 2026-11-22 (dropped unless marked built) |
|---|---|---|---|---|
| `Status` | `Device._status`, `Load` errors | Parent, `surface.tox` | yes: differs per machine and device | Memory (`tdu.Dependency`); par by expression |
| `Missing`, `Automapped`, `Pages` | `Mapping.report`, `Bind` | Parent, `surface.tox` | yes: follow targets, selection, map | As `Status` |
| `Page` | Device page actions, `Undo._show`, user | Parent, `surface.tox` | yes | Memory; see decisions |
| Page `Controls`: `bindExpr`, `label`, `normMin`, `normMax`, `mode` | `bindControls` on `Bind` | Parent, `surface.tox` | yes: owner ids and absolute paths, every edit or page | Removed; see decisions |
| Control par set, headers | `buildControls` on `Load` | Parent, `surface.tox` | no: changes with the profile only | Kept |
| `opexec_targets.par.op` | `Mapping.report` (constant, absolute paths) | `surface.tox` | yes | Expression on `SurfaceExt.Owners` |
| `table_map` rows | Edits, `retarget`, default rows | `surface.tox`, `Mapfile` | yes: every edit | File In DAT; see decisions |
| `table_bindings`, `table_state` | `Bind`, `Flush` | `surface.tox` | yes: every bind, every value change | Script DATs from memory |
| `table_device` | `Ports.write`, `Ports.close` | `surface.tox` | yes: empty during a reconnect | Script DAT from `Inport`, `Outport` |
| `Selected` of `view` | Page message `select` | `surface.tox` (parent of `view`) | yes | Memory |
| `Mapkey` | `buildPages` once, while empty; user | Parent, `surface.tox` | no: constant per project; cleared before a tox save | Built 2026-11-23; `Key` of `view` removed |
| `table_profile`, `text_page` | `syncfile` of `Profile`, `view.html` | `surface.tox`, `view.tox` | no: change with their files | Kept |
| `Mapurl`, `webserver`, `webrender`, `midiin`, `lfo_poll` pars | Expressions | Expression text | no | Kept |
| Target par values | Device, page, recall | Target owners | no | Also `<Preset>.values.tsv` on save |
| `Mode` | `ViewExt._perform` on `switch`, user | Parent, `surface.tox` | yes: every toggle on the page | Memory; see decisions |
| Preset list, warnings, change marks | `Folder`, `Marks` | Memory | no | Kept |
| `Preset` | `Library._choose`, user | Parent, `surface.tox` | yes: every recall, new, delete | Kept as user intent; empty: live. The one exception to the first rule |

## What marks a tox changed

- `savetoxes` saves every COMP with `COMP.dirty`: Ctrl+S (`All Dirty`), Ctrl+Alt+S, `Savealldirty`.
- `COMP.dirty` follows edits in an undo context: editor input, MCP calls (`savetoxes.py` comments).
- Writes from MIDI, web, timer and delayed callbacks have no undo context: no dirty (assumed).
- A target par edited in the parameter dialog runs `Flush` inside that context: `table_state` dirties `surface` (assumed).
- Device and page writes leave the target COMP clean (assumed): `savetoxes` skips it; the values file holds them.
- `savebackup` is on: `main.toe` also holds a copy of the surface network.
- Tested 2026-11-23 on a scratch COMP with an external tox, from an MCP call and from a delayed `run`:
  - No dirty: `bindExpr`, `mode` and value writes of the COMP's own pars; cell and par writes of a child.
  - Dirty: a child created.
- Seen 2026-11-23: `surface` clean and `surface.tox` unwritten after the owner checks (drops, pins, pages).
- Not tested: a write from a callback of an edit in the parameter dialog.
- So the bindings of page `Controls` do not cause a save of `surface.tox`; a save for another reason stores them.
- Seen 2026-11-23: `surface` dirty after a par of `view` changed to an expression in `onInitTD`.

## Rules

- Project data lives in pars of `surface`: its parent (the toe) stores them.
- A member an expression reads must be a dependable property (`TDFunctions.createProperty`).
- A plain attribute left `webrender` on an old value after an extension reload (seen 2026-11-23).
- Other derived state (`Status`, `Page`, `Mode`, `Selected`, tables) is written by code: it sets no dirty.
- A tox is saved on purpose in a default state ([PLAN](../PLAN.md#saving-the-toxes)).
- A file is written only when its text differs: an unchanged save leaves git clean.
- No Table DAT has a par that leaves its contents out of a save (`write` only adds a file write).

## Save callback

```mermaid
sequenceDiagram
  participant T as TouchDesigner
  participant X as execute_save
  participant H as Host
  participant F as Preset files
  T->>X: pre save
  X->>H: Save
  H->>F: write map
  H->>F: write values
  X->>H: send state
  T->>T: write toe
```

- `execute_save`: Execute DAT, `projectpresave` on; `onProjectPreSave()` calls `SurfaceExt.Save()`.
- Then `ViewExt.Send`: the page gets the note of the save at once.
- Runs before the toe is written (default callback text: "Called before the project is saved").
- Text: `toCells` of the map rows; `Store.values` of the number targets. Written as `<file>.tmp`, then `os.replace`.
- `OSError`: logged and shown in the page status line; nothing is raised into the save.
- Live state current: the surface is saved as the live state (`_live`); the current preset stays.
- Empty `Presetfolder`: the files go to the project folder.
- Triggers: File > Save, Save As, Ctrl/Cmd+S (native save), `project.save()`, MCP `save_project`.
- No trigger: `savetoxes` (also its part of Ctrl+S), Ctrl+Alt+S, `COMP.save`, `Save External .tox`.
- Rejected: Table DAT `write` (Write on Toe Save): order with `onProjectPreSave` unknown, contents stay in the tox.

## Decisions

| Question | Options | Recommendation |
|---|---|---|
| Page shown | `Page` par written by code; memory | Decided 2026-11-23: par written by code |
| Page `Controls` | Keep bound pars; Parameter Execute DAT on the targets | Decided 2026-11-23: keep the bound pars |
| Live map | Table DAT synced to `Mapfile`; File In DAT, edits write the file | Decided 2026-11-23: Table DAT |
| Mode | Memory, `Edit` at start; par | Decided 2026-11-23: par |
| No current preset at save | Write nothing; create `default`; write the live state | Decided 2026-11-22 (second): write the live state |
| Tox save hook | None; `OnPreSaveTox` of `savetoxes` (needs no outside reference) | None now; `OnPreSaveTox` later |

## Sources

- Verified in TouchDesigner 2025.33230 (read only): `surface` pars and tables as in the table; `dirty` false.
- Verified in TouchDesigner: Execute DAT `projectpresave`, `projectpostsave`; callbacks in `tdutils/DATScripts/executeDAT.py`.
- Verified in TouchDesigner: `projectpresavepulse` of `execute_save` runs `onProjectPreSave`.
- Seen 2026-11-22: a real project save in the live state wrote both `_live` files.
- Verified by the pulse (2026-11-22, superseded by the live state): a new folder got `default`; with `default` there, a numbered name.
- Verified in docs: `reloadcustom`, `savebackup`, Table DAT `syncfile`, `write`, `tdu.Dependency`.
- Verified in code: `comp/device.py`, `comp/mapping.py`, `comp/targets.py`, `comp/undo.py`, `view/view.py`.
- Assumed: dirty rules, Script DAT output not saved, `project.save()` fires the callback, native Ctrl+S save.
