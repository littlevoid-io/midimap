# Export

The standalone `midimap.tox`: the midimap COMP as one tox without external files, for projects that only use midimap.

- Planned as a GitHub Release artifact; the wheel leaves the toxes out (`exclude = ["*.tox"]`).

## Export

Pulse `Exporttox` (page `Dev` of `midimap`).

- Writes to `Exportpath` (`MidimapExt.Export`).
- Textport: `midimap.tox written to <path>` (info) or `The export of midimap.tox failed: <error>`.
- `Exportpath` default: expression `EXPORT_PATH` (`td/comp/devpars.py`), `dist/midimap.tox` in the folder of `midimap.tox` (git-ignored).
- In this repo: `src/midimap/dist/midimap.tox` (git-ignored).
- In code: `export(source, path)` in `td/export/build.py`; `ROOT` there is the midimap folder (`src/midimap`).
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
- The saved file then gets `Active`, `Driver`, `Panelactive`, `Mapfile`, `Panelkey`, `Profile` back at their defaults (`td/export/defaults.py`).
- Each of them must differ from its default in the copy: the file holds a line only for those.
- That step edits the file with `toeexpand` and `toecollapse`: the staged copy never holds these values.
- A load of the tox: `Active` on, `Driver` `auto` ([automatic driver](device.md#automatic-driver)), ports found by name, panel on, map file `presets/_working.map.tsv`.
- `Profile` at its default: the profile of the device in use, from the files extracted from the zip.
- No device of the menu present: `generic`, which has no profile; `Status` shows the profile error until one is plugged in.
- No pair answered: `no answer from the device`.
- The first start makes a key (`ensureKey`); no key is in the file.
- The node shows the panel: operator viewer `./panel`, viewer on.
- Do not load the tox into the project of its source, or a toe in that folder: they share map file, presets, device and panel port.
- The saved tox keeps page `Dev` with `Version`, `Versionnote`, `Build` only; `toeexpand` of it shows no key.

## Contents

| Part | Where in the tox |
|---|---|
| Network of `midimap` and `panel` | The COMP `midimap`; `externaltox` empty |
| Python files of the DATs | Their text; sync off, `file` empty; imports renamed |
| `panel.html` | `panel/text_page` |
| Profile | `table_profile`, synced to `Profile`: the profile of the device in use |
| The wheel's files by `TOUCHDESIGNER`, but `panel.html` | `midimap.zip` in the VFS of `midimap` |
| Importer | `local/modules/midimap_importer` (`td/export/importer.py`) |

- Size: about 400 KB; a zip of about 200 KB, 160 entries.
- Private name: `SOURCE` (`midimap`) becomes `PRIVATE` (`_midimap`) in every import (`td/export/bundle.py`).
- Zip layout: `_midimap/<path>` of each file; an empty package init in each folder of a module without one.
- `TOUCHDESIGNER`: `.py`, `.tsv`, `.html` below `midimap/` but `browser/`; no notes, no stubs.
- The set: that rule on the source tree (`bundle.tree`, `bundle.packed`); a DAT file outside it fails the export.
- `panel.html` is the text of `text_page`, not in the zip; the Python files of the DATs are in both (modules import them).
- Same list as the wheel: `tests/test_export.py` builds it (`uv build`) and compares both by the rule.
- No `uv build` at export time: TouchDesigner may lack `uv`; a first build fetches the backend from the network.
- File expressions: pars whose expression or default names `fileFolder`, found and cleared (`td/export/library.py`).
- These are DAT `file` pars and `externaltox` of `panel`.

## Importer

- Each DAT that imports `_midimap` first imports `midimap_importer`.
- TouchDesigner finds that DAT in `local/modules` from any DAT inside `midimap`.
- The DAT registers a finder first in `sys.meta_path` with the zip from the VFS.
- The same zip again: nothing changes. Another zip replaces the finder and its loaded modules.
- Files that are no modules (`error.html`, `loading.html`, device tables) are written once to `%TEMP%/midimap/<digest>`; `__file__` points there.
- `access.py` and `loading.py` read them next to `__file__` at import.

## Limits

- One version of `midimap.tox` per TouchDesigner session: modules are shared under `_midimap`.
- The tox holds the built page (one HTML file with scripts, styles, fonts), not its sources in `web/`.
- Page `Dev` keeps `INFO` (`Version`, `Versionnote`, `Build`); `dropTools` destroys `TOOLS` (`td/comp/devpars.py`).
- `dropTools` raises when page `Dev` holds a par not in `DEVELOPMENT`.
- `Build` is the short git commit, with `+dirty` when tracked files are changed (`td/export/revision.py`).
- The zip holds every module of `td/`, the export modules too.
- The copy loads `panel` from the saved `td/panel/panel.tox`: save it before an export when its operators changed.
- `Profile` default `MidimapExt.ProfileFile()`: no file expression; empty in the copy (`NEUTRAL`), default in the file.
- The zip holds every device: driver modules (the catalog imports them by name) and tables.

## Project devices

- The tox reads `Devicefolder` (default `devices`) of the project that loads it ([device folders](device.md#device-folders)).
- A project `driver.py` writes `from midimap.drivers.driver import Driver`, as in the repo.
- It runs from its file with its `midimap` imports under `_midimap`: its class subclasses the zip's `Driver`.
- So one folder works with the exported tox and with a checkout (`vendor/midimap`).
- Not checked yet: an export with the `Profile` line in `DEFAULTS` (run `Exporttox` once and load the tox).
- A second midimap COMP in one project shares the preset folder `presets` unless one is changed.
- An export run while the timeline is paused: not checked.
- The extension may start before the copy is destroyed; its delayed start then hits a deleted COMP (textport only).
- A second midimap COMP on this machine: the panel port moves up from 9981 ([protocol](panel-host.md#port)).
- Not checked: macOS.
