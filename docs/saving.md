# Saving

What is stored where, what a project save writes, and how the toxes are saved.

## Where data lives

- Parent: the toe or tox holding `midimap`; with `reloadcustom` off its par values win on load.
- A tox save writes the COMP's own pars and every child: each row below reaches `midimap.tox`.

| Data | Written by | Stored in | Changes between saves |
|---|---|---|---|
| `Status` | `Device._status`, `Load` errors | Parent, `midimap.tox` | Per machine and device |
| `Unbound`, `Followedoperator`, `Pages` | `CompSurface._report`, `Mapping.paged` | Parent, `midimap.tox` | Follow targets, selection, map |
| `Page` | Device page actions, `Undo._show`, user | Parent, `midimap.tox` | Every page change |
| Page `Controls`: `bindExpr`, `label`, `normMin`, `normMax`, `mode` | `bindControls` on `Bind` | Parent, `midimap.tox` | Owner ids and paths, every edit or page |
| Control par set, headers | `buildControls` on `Load` | Parent, `midimap.tox` | With the profile only |
| `opexec_targets.par.op` | `CompSurface._report` (absolute paths) | `midimap.tox` | When the target owners change |
| `table_map` rows | Edits, `retarget`, default rows | `midimap.tox`, `Mapfile` | Every edit |
| `table_bindings`, `table_state` | `Bind`, `Flush` | `midimap.tox` | Every bind, every value change |
| `table_device` | `Ports.open`, `Ports.close` | `midimap.tox` | Each pair tried; empty during a reconnect |
| `Inportused`, `Outportused` | `Ports.opened`, `Ports.close` | Parent, `midimap.tox` | Per machine and device |
| `Selected` of `panel` | Page message `select` | `midimap.tox` | Every selection |
| `w`, `h` of `panel` | Its window (`sizefromwindow`), `Place.open` | `panel.tox` | Every window resize |
| `winw`, `winh`, `winoffsetx`, `winoffsety` of `window_panel` | `Place.open` | `panel.tox` | Every open |
| `Panelx`, `Panely`, `Panelwidth`, `Panelheight` | `Place.store`, user | Parent, `midimap.tox` | Every resize, enter, leave, project save |
| `Panelkey` | `buildPages` once, while empty; user | Parent, `midimap.tox` | No: constant per project |
| `table_profile`, `text_page` | `syncfile` of `Profile`, `panel.html` | `midimap.tox`, `panel.tox` | With their files |
| `Panelurl`, `webserver`, `webrender`, `midiin`, `lfo_poll` pars | Expressions | Expression text | No |
| `Panelmode` | `PanelExt._perform` on `switch`, user | Parent, `midimap.tox` | Every mode toggle |
| `Preset` | `Library._choose`, user | Parent, `midimap.tox` | Every recall, new, delete |
| Target par values | Device, page, recall | Target owners, `<Preset>.values.tsv` | No |
| Preset list, warnings, change marks | `Folder`, `Marks` | Memory | No |

## Rules

- Project data lives in pars of `midimap`: its parent (the toe) stores them.
- The page shown is the par `Page`; the mode is the par `Panelmode`; both are written by code.
- The live map is `table_map`, a Table DAT synced to `Mapfile`.
- The pars of page `Controls` stay bound to their targets.
- A member an expression reads is a dependable property (`TDFunctions.createProperty`).
- A plain attribute can leave `webrender` on an old value after an extension reload.
- A file is written only when its text differs: an unchanged save leaves git clean.
- No Table DAT par leaves its contents out of a save (`write` only adds a file write).

## What marks a tox changed

- `savetoxes` saves every COMP with `COMP.dirty`: Ctrl+S (`All Dirty`), Ctrl+Alt+S, `Savealldirty`.
- `COMP.dirty` follows edits in an undo context: editor input, MCP calls (`savetoxes.py` comments).
- No dirty: code writes of pars, `bindExpr`, `mode` and of child cells and pars.
- Dirty: a child created; a par of `panel` changed to an expression in `onInitTD`.
- So a map edit or a bind causes no save of `midimap.tox`; a save for another reason stores them.
- A target par edited in the parameter dialog can dirty `midimap`: its `Flush` runs in that undo context.
- Device and page writes leave the target COMP clean; the values file holds the values.
- `savebackup` is on: the toe also holds a copy of the midimap network.

## Project save

```mermaid
sequenceDiagram
  participant T as TouchDesigner
  participant X as execute_save
  participant H as Host
  participant F as Preset files
  T->>X: pre save
  X->>H: Save
  H->>F: write map and values
  H->>H: state at the end of the frame
  T->>T: write toe
```

- `execute_save`: Execute DAT, `projectpresave` on; `onProjectPreSave()` calls `MidimapExt.Save()`.
- Writes `<Preset>.map.tsv` and `<Preset>.values.tsv` of the current preset.
- Live state current: writes `_live.map.tsv` and `_live.values.tsv`; no preset is created.
- Then `Host.save` asks for the state: the page gets the note of the save at the end of the frame.
- Text: `toCells` of the map rows; `Store.values` of the number targets; `<file>.tmp`, then `os.replace`.
- `OSError`: logged and shown in the page status line; nothing is raised into the save.
- Empty `Presetfolder`: the files go to the project folder.
- Triggers: File > Save, Save As, Ctrl/Cmd+S (native save), `project.save()`, MCP `save_project`.
- No trigger: `savetoxes` (also its part of Ctrl+S), Ctrl+Alt+S, `COMP.save`, `Save External .tox`.
- Tox saves run no midimap code and write no preset.

## Saving the toxes

Save `midimap.tox` and `panel/panel.tox` from a development instance of `midimap` in a default state: no project paths, no key. Run each step in its own script call.

1. Copy the map file. Note `Mapfile`, `Followselection`, `Page`, `Layer`, `Panelnetworkaccess`, `Panelmode`, `Paneldriveinedit`, `Presetfolder`, `Preset`, `Changemarks`, `Panelkey`, `Panelkeyrequired`, `Selected` of `panel`.
2. Close `window_panel`; set `w`, `h` of `panel` and `winw`, `winh` of `window_panel` to 1100 x 600, `winoffsetx`, `winoffsety` to 410, 240, and `Panelx`, `Panely`, `Panelwidth`, `Panelheight` to their defaults. Set `Panelmode` `edit`, `Paneldriveinedit` on, `Presetfolder` to a folder without presets (empty is the project folder).
3. Set `Preset` empty (the live state; the pick recalls nothing).
4. Turn `Followselection` and `Panelnetworkaccess` off, remove the auto group, set `Page` 1, `Layer` 1, `Selected` empty.
5. Turn `Panelkeyrequired` on; set `Panelkey` empty (a new key is made at the next start) and `Mapfile` empty (detaches `table_map`).
6. Clear `table_map`: `Load` fills it with the default rows of the profile.
7. Set `Presetfolder` to its default `presets`; `Preset` stays empty.
8. Check: no errors, `Panelurl` empty, default rows in `table_map` and `table_bindings`, `window_qr` and `window_panel` closed, `Changemarks` on, `mousewheel` and `sizefromwindow` of `panel` on.
9. Move the map file out of its folder. Save `panel`; then, in one call: clear `table_map`, set `Mapfile` to its default, save `midimap`, set `Mapfile` empty (saved empty, with the default path; `Load` refills the table a frame later).
10. Move the map file back; set `Mapfile` back; compare the map file with its copy.
11. Set `Presetfolder` to the folder without presets, then `Preset` (finds no files, recalls nothing), then `Presetfolder` (current without a recall).
12. Set the other pars back, also `Changemarks`; pulse `Reload`; open the panel again (`Panelopen`); delete the copy.

## Reload after a Python change

- Remove the `midimap*` entries from `sys.modules`.
- Force-cook the `.py` DATs of `midimap` and `panel`; pulse `reinitextensions` on both.
- Use the extensions in a later call. New pars: `MidimapExt.Build`.
- `Build` destroys a par found on another page and makes it again at its default (`ParamManager.ensureParameter`).
- To move a page: rename the page object first, then `Build`.
- A stale constant under an expression par (seen on `Exportpath`): set `val = ''`, then restore the expression and `ParMode.EXPRESSION`.
- Editing a `.py` file while TouchDesigner runs re-syncs its DAT and rebuilds the extension with the loaded modules.
- That rebuild loses the auto group and the state of `Joins`.
- An import of a name the loaded modules lack leaves the COMP without its extension: reload the modules.
