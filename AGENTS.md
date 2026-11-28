# Agent guide

Use: [README.md](README.md). Setup of a clone, commands, checks: [docs/development.md](docs/development.md). Principles: [docs/principles.md](docs/principles.md).

## What it is

- A MIDI controller mapping library: controls of a device bound to parameters, with pages, layers, presets and a panel.
- One Python core (`src/midimap/core`, `drivers`) runs in two hosts: TouchDesigner and a browser (Pyodide).
- TouchDesigner host: `src/midimap/td/` (`midimap.py`, callbacks, `comp/`, `panel/`, `base/`, `weblink/`, `export/`).
- Its tox stays at `src/midimap/midimap.tox`: the path consumers load (`externaltox`), beside `devices/` of `Profile`.
- Browser host: `src/midimap/browser/` in a worker, the npm package `@littlevoid/midimap` in `web/`.
- The panel page (Vue, `web/src`) serves both: `panel.html` in TouchDesigner, `mountPanel` in web apps.
- The Python package has no runtime dependencies; Python 3.11 or later (TouchDesigner's version).

## Concepts

| Term | Meaning |
|---|---|
| Midimap | This library and its COMP `midimap`: the hardware side, for any controller |
| mapping | Controls to parameters and actions: the map, Follow, pages |
| host | What runs `core` and serves the panel: TouchDesigner, or a browser (Pyodide, Web MIDI) |
| panel | The web page of Midimap; in TouchDesigner also its COMP `panel` |
| device | A folder `devices/<id>/`: profile, driver table, notes, optional `driver.py` |
| driver | IO for one device: `Driver` on its driver table, or a subclass in `driver.py` |
| profile | The device layout file (`devices/<id>/profile.tsv`) |
| map | The bindings table: `table_map`, `Mapfile` |
| target | A parameter, `<owner>:<parameter>`, or an action |
| page | One full set of bindings for the controller |
| layer | Rows laid over the base rows while shown ([layers](docs/layers.md)) |
| group | Rows of the map with the same `group` cell |
| Follow | Mapping of the selected operator or folder: the auto group (`Followselection`) |
| manual, auto | Rows from the map; rows made by Follow (in memory, manual wins) |
| preset | Manual map rows and their values, two tsv files, recalled on demand |
| live state | Midimap without a current preset (`Live`, files `_live.*`) |
| plan | An edit as the map before and after; applied by `Undo.commit` as one undo step |
| action | A target that runs a function: `page.*`, `preset.*`, `layer.*`, a flagged pulse ([actions](docs/actions.md)) |

- Map rows bind a control to a target per page and layer ([formats](docs/formats.md#map)).
- `Host.apply` is the one write path for values and actions ([values](docs/values.md#write-path)).
- `core` reaches its host through seven ports ([host ports](docs/host-ports.md)).
- `state` and `bindings` go to the pages at most once per host frame (`core/tells.py`).

## Behaviour rules

- `core`, `drivers` and `devices` import the standard library only; no TouchDesigner, no host code.
- A device is one folder `devices/<id>/`; the catalog finds it, nothing registers it.
- A behaviour shared by both hosts lives in `core`, with a vector in `spec/vectors/` or a trace in `spec/traces/`.
- A new page message: change `spec/protocol.json` and `core/protocol.py`; a test compares them.
- Tables of actions, styles, curves, palette: edit `spec/*.json`, then run `spec/generate.py`.
- Generated files (`core/spec.py`, `spec/curves.json`, `spec/traces`, `td/panel/panel.html`) are rebuilt, never edited.
- The parameter owns the value; nothing is added to target COMPs; no per-frame Python in TouchDesigner.
- Callbacks call extension methods only; the toxes reference them by path (`parent().fileFolder + '/td/<file>'`).
- A moved file needs its `file` par set again in TouchDesigner and the tox saved.
- `.tox` files are binary: change them in TouchDesigner, then save from a default state ([saving the toxes](docs/saving-toxes.md)).
- No aliases or migration code for renamed pars, files or targets.
- A custom par is never renamed in TouchDesigner: new par, value copied, old par destroyed (the rename dialog can crash).
- The version lives in `src/midimap/version.py` and `web/package.json`; change both (`tools/version.py`).

## Architecture

- Layers, flows, data: [docs/architecture.md](docs/architecture.md).
- Import root `midimap`: `src/midimap` with an empty `__init__.py`; importable once `src` is on `sys.path`.
- No stand-in package module: `import midimap` loads the real package outside TouchDesigner too.
- TD globals for imported modules: `midimap.td.base.td` (`td.pyi` for the type checkers).
- The wheel (hatchling, `uv build`) holds `src/midimap` without the toxes; the tox is a release artifact.
- `midimap.zip` of the browser host: the wheel's `core`, `drivers`, `browser`, `devices` files, one rule (`web/build/sources.ts`).
- `midimap.zip` of the exported tox: the wheel's files but `browser/`, one rule (`TOUCHDESIGNER`, `td/export/bundle.py`).
- npm workspaces in the root `package.json`: `web`, `examples/web-vite`; one lock file, in the root.

## Code map

| Path | Content |
|---|---|
| `src/midimap/core`, `drivers` | Rules, value math, host logic, the table driver `Driver` ([code.md](docs/code.md)) |
| `src/midimap/midimap.tox` | The COMP; its DATs load the files of `td/` |
| `src/midimap/td/comp`, `td/midimap.py`, `td/*exec_*.py`, `td/*_callbacks.py` | TouchDesigner host of the COMP ([code.md](docs/code.md#touchdesigner-host)) |
| `src/midimap/td/panel`, `td/weblink` | Panel COMP, panel server, web link |
| `src/midimap/td/base` | TouchDesigner helpers: extension base, pars, TD globals, threads |
| `src/midimap/td/export` | Standalone tox export ([export.md](docs/export.md)) |
| `src/midimap/browser` | Browser host ports and bridge (Python) |
| `src/midimap/devices` | One folder per device: profile, notes, driver table, driver module; the catalog, the loader of project device folders |
| `spec/` | Protocol schema, tables, vectors, traces ([spec.md](docs/spec.md)) |
| `tests/` | pytest suite |
| `web/src` | Panel page, browser host (`host/`), adapters (`adapters/`), dev pages (`dev/`) |
| `web/build`, `web/scripts`, `web/tests` | Package build, test runners and `fresh`, vitest suite |
| `web/scripts/screenshots.ts`, `screenshots/` | `docs/screenshots` in Playwright: shots of the fixture host (`shots.ts`), device layouts from the browser host (`layouts.ts`) |
| `tools/version.py` | Version check |
| `tools/profilecheck.py`, `probelog.py` | Checks of a new device's profile; summary of a probe log ([new-device.md](docs/new-device.md)) |
| `tools/tag.py`, `tools/distcheck.py` | Release tag of the version; no tox in the wheel and sdist, run-time files in the wheel |
| `tools/toxcheck.py`, `tools/hooks` | Project state in the toxes (local only); opt-in git hooks running it ([saving-toxes](docs/saving-toxes.md#check)) |
| `.github/workflows/midimap.yml` | CI |
| `.github/workflows/release.yml` | Draft release, npm and PyPI by trusted publishing ([release.md](docs/release.md)) |
| `examples/` | A Vite app with the npm package; a TouchDesigner project with the tox |

## Working conventions

- Checks after a Python or web change: [development.md](docs/development.md#checks).
- Install npm packages in the root (`npm ci`); a package path in code resolves through Node, never `node_modules/...`.
- Reload in TouchDesigner after a Python change: [development.md](docs/development.md#reload-after-a-python-change).
- Docs: README for users; `docs/<topic>.md` of about 100 lines, bullets and tables; each fact in one file.
- Par names: group prefix + label, no spaces, one capital, no abbreviations (`Panelmode`, `Followselection`).
- Prefixes: `Panel` (the panel), `Follow` (the auto group). Toggles name what is on; pulses start with a verb.
- Action pulses keep names from their action id (`Presetnext` for `preset.next`).
- Help texts name inputs (`in_profile`, `in_driver`), never an index or a device model.
- No `midimap_` prefix in file names.
- Size limit exception: `core/protocol.py`, one flat set of typed dicts.
- Commits: Conventional Commits.

## Docs

Using Midimap:

- [Mapping](docs/mapping.md): drops, colors, groups, Follow, copy and paste, undo.
- [Pages](docs/pages.md): pages, the draft page, pins.
- [Layers](docs/layers.md): layers, holds, Shift bindings, defaults.
- [Actions](docs/actions.md): built-in actions, button menu, flagged pulses, page `Actions`.
- [Presets](docs/presets.md): model, live state, names, change marks, recall order.
- [Preset renames](docs/renames.md): target renames applied to preset files.
- [Panel](docs/panel.md): display, page maps, selection, lights, preset cell, other machines.
- [Panel edit tools](docs/panel-edit.md): tab bar, control tab, curves, keys, drags.
- [Perform](docs/perform.md): modes, gestures, fine adjustment, hover.
- [Component pars](docs/component.md): pars, greyed-out pars, inputs, targets.
- [Troubleshooting](docs/troubleshooting.md): device status, paused timeline, panel, edits.

Building on Midimap:

- [Principles](docs/principles.md): use, one core, devices as data, panel access, not done.
- [Development](docs/development.md): setup, key commands, checks, reload, troubleshooting.
- [Architecture](docs/architecture.md): layers, flows, data; figures in [data-flow.html](docs/data-flow.html).
- [Code map](docs/code.md): core, TouchDesigner host, browser host modules.
- [Host ports](docs/host-ports.md): the seven ports of `core`, implementations, seams.
- [Formats](docs/formats.md): profile, map, values, driver table.
- [Values](docs/values.md): value math, write path, page input, rate.
- [Device](docs/device.md): start, port detection, automatic driver, reconnect, device folders.
- [Device feedback](docs/feedback.md): display text, LED levels, pulse lights.
- [New device](docs/new-device.md): agent instruction to add a controller; [Python driver](docs/new-device-driver.md).
- [Protocol](docs/protocol.md): page messages, version, targets; [web link](src/midimap/td/weblink/README.md).
- [Panel in TouchDesigner](docs/panel-host.md): server, port, window, size, cursor, input.
- [Saving](docs/saving.md): TouchDesigner storage, project save; [saving the toxes](docs/saving-toxes.md).
- [Export](docs/export.md): the standalone tox.
- [Spec and tests](docs/spec.md): spec folder, vectors, suites, CI.
- [Browser host](docs/browser.md): worker, start, device, store, limits; [adapters](docs/adapters.md).
- [Web page](docs/web.md): stack, mount, code, dev pages, fixture host.
- [Package](docs/package.md): npm entries, build, bundled parts, run time; [package README](web/README.md).
- [Release](docs/release.md): steps, workflow, one-time setup.
- Examples: [Vite app](examples/web-vite), [TouchDesigner](examples/touchdesigner).
