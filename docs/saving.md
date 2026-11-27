# Saving

What midimap stores in TouchDesigner, what a project save writes, how the toxes are saved, and how to reload code.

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
- A member an expression reads is a dependable property (`TDFunctions.createProperty`): a plain attribute can go stale.
- A file is written only when its text differs: an unchanged save leaves git clean.
- No Table DAT par leaves its contents out of a save (`write` only adds a file write).

## What marks a tox changed

- `COMP.dirty` follows edits in an undo context: editor input, MCP calls.
- Not dirty: code writes of pars, `bindExpr`, `mode`, child cells and pars.
- Dirty: a child created; a par of `panel` changed to an expression in `onInitTD`.
- So a map edit or a bind does not mark `midimap.tox` for a save of dirty COMPs; a save for another reason stores them.
- A target par edited in the parameter dialog can dirty `midimap`: its `Flush` runs in that undo context.
- Device and page writes leave the target COMP clean; the values file holds the values.
- `savebackup` is on: the toe also holds a copy of the midimap network.

## Project save

```mermaid
sequenceDiagram
  participant T as TouchDesigner
  participant X as Save hook
  participant H as Host
  participant F as Preset files
  T->>X: pre save
  X->>H: Save
  H->>F: write map and values
  H->>H: state at frame end
  T->>T: write toe
```

- `execute_save`: Execute DAT, `projectpresave` on; `onProjectPreSave()` calls `MidimapExt.Save()`.
- Writes `<Preset>.map.tsv` and `<Preset>.values.tsv` of the current preset.
- Live state current: writes `_live.map.tsv` and `_live.values.tsv`; no preset is created.
- Then `Host.save` asks for the state: the page gets the note of the save at the end of the frame.
- Writes go to `<file>.tmp`, then `os.replace`; an `OSError` is logged and shown, never raised into the save.
- Triggers: File > Save, Save As, Ctrl/Cmd+S (native save), `project.save()`, MCP `save_project`.
- No trigger: tox saves (`COMP.save`, `Save External .tox`, tools that save dirty COMPs); they write no preset.

## Saving the toxes

- A save of the COMP in a consumer project writes that project's state into the library's `midimap.tox`.
- Steps, saved state, key handling, the check `tools/toxcheck.py` and its git hook: [saving-toxes.md](saving-toxes.md).

## Reload after a Python change

- Remove the `midimap*` entries from `sys.modules`.
- Force-cook the `.py` DATs of `midimap` and `panel`; pulse `reinitextensions` on both.
- Use the extensions in a later call. New pars: `MidimapExt.Build`; to move a page, rename the page object first.
- A stale constant under an expression par (seen on `Exportpath`): set `val = ''`, then restore the expression and `ParMode.EXPRESSION`.
- Editing a `.py` file re-syncs its DAT and rebuilds the extension with the loaded modules; the auto group is lost.
- An import of a name the loaded modules lack leaves the COMP without its extension: reload the modules.
