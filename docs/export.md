# Export

The standalone `midimap.tox`: the midimap COMP as one tox without external files, for projects that only use midimap.

- Planned as a GitHub Release artifact; the wheel leaves the toxes out (`exclude = ["*.tox"]`).

## Export

Pulse `Exporttox` (page `Dev` of `midimap`).

- Writes to `Exportpath` (`MidimapExt.Export`).
- Textport: `midimap.tox written to <path>` (info) or `The export of midimap.tox failed: <error>`.
- `Exportpath` default: expression `EXPORT_PATH` (`comp/devpars.py`), `dist/midimap.tox` in the folder of `midimap.tox` (git-ignored).
- In this repo: `src/midimap/dist/midimap.tox` (git-ignored).
- In code: `export(source, path)` in `export/build.py`; `ROOT` there is the midimap folder.
- The source COMP is only read: no par, file or tox of it changes.
- The copy is built in `midimap_export` beside the source and destroyed afterwards.
- An existing `midimap_export` stops the export: destroy it first.
- `midimap_export` gets a placeholder `externaltox` in the folder of the source tox: never loaded or saved.
- With it, the `fileFolder` expressions of the copy name the source's files while staged.
- After a Python change of the export: reload the module (`importlib.reload`).

## Inert copy

The copy never opens a MIDI port or a server, and never holds the key in a saved file.

| Step | What | Why |
|---|---|---|
| 1 | Parent shortcut `Midimap` on the empty copy | `parent.Midimap` of the panel operators names the copy from their first cook |
| 2 | Custom pars copied, reset to defaults, `Exporttox`, `Exportpath`, `Rebuildpanel` destroyed, `Version` and `Build` (the commit) written, then `NEUTRAL` | No operator exists yet: the live values do nothing |
| 3 | `table_device`, `table_map`, `table_state`, `table_bindings` copied alone, emptied | The MIDI operators read their ports from `table_device` |
| 4 | The other operators copied | `midiin`: `Active` off; `midiout`: no port; `webserver`, `webrender`: `Panelactive` off |
| 5 | `opexec_targets` watches nothing; `execute_save` off until the save | No preset file is written while staged |
| 6 | Extension pars set last | `MidimapExt` starts with the copy complete and neutral |

- `NEUTRAL`: `Active`, `Panelactive`, `Followselection`, `Pollalways` off; `Driver` `generic`; `Inport`, `Outport`, `Panelkey`, `Mapfile`, `Profile`, `Preset` empty.
- Empty ports are found by name; the generic driver finds none: no port opens, nothing is sent.
- The saved file then gets `Active`, `Driver`, `Panelactive`, `Mapfile`, `Panelkey` back at their defaults (`export/defaults.py`).
- Each of them must differ from its default in the copy: the file holds a line only for those.
- That step edits the file with `toeexpand` and `toecollapse`: the staged copy never holds these values.
- A load of the tox: `Active` on, driver `lcxl3`, ports found by name, panel on, map file `presets/_working.map.tsv`.
- No XL3 port: `Status` `device not connected`; no pair answered: `no answer from the device`.
- The first start makes a key (`ensureKey`); no key is in the file.
- The node shows the panel: operator viewer `./panel`, viewer on.
- Do not load the tox into the project of its source, or a toe in that folder: they share map file, presets, device and panel port.
- The saved tox has 6 pages, no `Dev`; `toeexpand` of it shows no key.

## Contents

| Part | Where in the tox |
|---|---|
| Network of `midimap` and `panel` | The COMP `midimap`; `externaltox` empty |
| Python files of the DATs | Their text; sync off, `file` empty; imports renamed |
| `panel.html` | `panel/text_page` |
| Profile | `table_profile`: the XL3 profile; `Profile` empty |
| Modules: the midimap modules the DATs import | `midimap.zip` in the VFS of `midimap` |
| Importer | `local/modules/midimap_importer` (`export/importer.py`) |

- Size: about 385 KB; a zip of about 130 entries.
- Private name: `SOURCE` (`midimap`) becomes `PRIVATE` (`_midimap`) in every import (`export/bundle.py`).
- Zip layout: `_midimap/<package>/<module>.py`, empty package inits, `_midimap/panel/*.html`.
- Every package init is empty, `_midimap/__init__.py` too: an import of a name from a package init fails the export.
- The module set: imports of the DAT texts, followed through the files (`bundle.closure`).
- File expressions: pars whose expression or default names `fileFolder`, found and cleared (`export/library.py`).
- These are DAT `file` pars, `externaltox` of `panel` and the `Profile` default.

## Importer

- Each DAT that imports `_midimap` first imports `midimap_importer`.
- TouchDesigner finds that DAT in `local/modules` from any DAT inside `midimap`.
- The DAT registers a finder first in `sys.meta_path` with the zip from the VFS.
- The same zip again: nothing changes. Another zip replaces the finder and its loaded modules.
- `error.html`, `loading.html` are written once to `%TEMP%/midimap/<digest>`; `__file__` points there.
- `access.py` and `loading.py` read them next to `__file__` at import.

## Limits

- One version of `midimap.tox` per TouchDesigner session: modules are shared under `_midimap`.
- The tox holds the built page (one HTML file with scripts, styles, fonts), not its sources in `web/`.
- Page `Dev` is removed from the tox: its pars (`DEVELOPMENT` in `comp/devpars.py`), then the page (`dropDev`).
- `dropTools` raises when page `Dev` holds a par not in `DEVELOPMENT`.
- `Build` is the short git commit, with `+dirty` when tracked files are changed (`export/revision.py`).
- The zip holds the export modules: `midimap.py` imports `export/build.py` for `Export`.
- The copy loads `panel` from the saved `panel.tox`: save it before an export when its operators changed.
- `Profile` default `me.fileFolder + '/devices/' + me.par.Driver.eval() + '/profile.tsv'`: cleared in the copy; `table_profile` holds the profile.
- The zip holds every device: driver modules (the catalog imports them by name) and tables (`export/bundle.py`).
- A second midimap COMP in one project shares the preset folder `presets` unless one is changed.
- An export run while the timeline is paused: not checked.
- The extension may start before the copy is destroyed; its delayed start then hits a deleted COMP (textport only).
- A second midimap COMP on this machine: the panel port moves up from 9981 ([protocol](panel-host.md#port)).
- Not checked: macOS.
