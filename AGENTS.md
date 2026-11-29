# Agent guide

Use: [README.md](README.md). Setup of a clone, commands, checks: [docs/dev/development.md](docs/dev/development.md). Principles: [architecture](docs/dev/architecture.md#principles). All docs: [docs/README.md](docs/README.md).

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
| action | A target that runs a function: `page.*`, `preset.*`, `layer.*`, a flagged pulse ([actions](docs/layers.md#actions)) |

- Map rows bind a control to a target per page and layer ([formats](docs/formats.md#map)).
- `Host.apply` is the one write path for values and actions ([write path](docs/dev/architecture.md#write-path)).
- `core` reaches its host through seven ports ([host ports](docs/dev/architecture.md#host-ports)).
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
- `.tox` files are binary: change them in TouchDesigner, then save from a default state ([saving the toxes](docs/agents/saving-toxes.md)).
- No aliases or migration code for renamed pars, files or targets.
- A custom par is never renamed in TouchDesigner: new par, value copied, old par destroyed (the rename dialog can crash).
- The version lives in `src/midimap/version.py` and `web/package.json`; change both (`tools/version.py`).

## Architecture

- Layers, flows, data: [docs/dev/architecture.md](docs/dev/architecture.md).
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
| `src/midimap/core`, `drivers` | Rules, value math, host logic, the table driver `Driver` ([architecture](docs/dev/architecture.md)) |
| `src/midimap/midimap.tox` | The COMP; its DATs load the files of `td/` |
| `src/midimap/td/comp`, `td/midimap.py`, `td/*exec_*.py`, `td/*_callbacks.py` | TouchDesigner host of the COMP ([network](docs/dev/touchdesigner-host.md#network)) |
| `src/midimap/td/panel`, `td/weblink` | Panel COMP, panel server, web link |
| `src/midimap/td/base` | TouchDesigner helpers: extension base, pars, TD globals, threads |
| `src/midimap/td/export` | Standalone tox export ([export](docs/dev/touchdesigner-host.md#export)) |
| `src/midimap/browser` | Browser host ports and bridge (Python) |
| `src/midimap/devices` | One folder per device: profile, notes, driver table, driver module; the catalog, the loader of project device folders |
| `spec/` | Protocol schema, tables, vectors, traces ([tests](docs/dev/development.md#tests)) |
| `tests/` | pytest suite |
| `web/src` | Panel page, browser host (`host/`), adapters (`adapters/`), dev pages (`dev/`) |
| `web/build`, `web/scripts`, `web/tests` | Package build, test runners and `fresh`, vitest suite |
| `web/scripts/screenshots.ts`, `screenshots/` | `docs/screenshots` in Playwright: shots of the fixture host (`shots.ts`), device layouts from the browser host (`layouts.ts`) |
| `tools/version.py` | Version check |
| `tools/profilecheck.py`, `probelog.py` | Checks of a new device's profile; summary of a probe log ([new device](docs/agents/new-device.md)) |
| `tools/tag.py`, `tools/distcheck.py` | Release tag of the version; no tox in the wheel and sdist, run-time files in the wheel |
| `tools/toxcheck.py`, `tools/hooks` | Project state in the toxes (local only); opt-in git hooks running it ([tox check](docs/dev/release.md#tox-check)) |
| `.github/workflows/midimap.yml` | CI |
| `.github/workflows/release.yml` | Draft release, npm and PyPI by trusted publishing ([release](docs/dev/release.md)) |
| `examples/` | A Vite app with the npm package; a TouchDesigner project with the tox |

## Working conventions

- Checks after a Python or web change: [development](docs/dev/development.md#commands).
- Install npm packages in the root (`npm ci`); a package path in code resolves through Node, never `node_modules/...`.
- Reload in TouchDesigner after a Python change: [development](docs/dev/development.md#reload-after-a-python-change).
- Docs: `docs/` for users, `docs/dev/` for contributors, `docs/agents/` for agent runbooks; index in `docs/README.md`.
- A doc opens with 2 to 4 plain sentences: what the thing is, what it lets you do, how it works.
- Then use cases, the flow, entry points (linked to source) and gotchas; under 100 lines; each fact in one file.
- Not in a doc: what a help text, a tooltip, a type or a docstring already says. Improve those instead and link the source.
- Par names: group prefix + label, no spaces, one capital, no abbreviations (`Panelmode`, `Followselection`).
- Prefixes: `Panel` (the panel), `Follow` (the auto group). Toggles name what is on; pulses start with a verb.
- Action pulses keep names from their action id (`Presetnext` for `preset.next`).
- Help texts name inputs (`in_profile`, `in_driver`), never an index or a device model.
- No `midimap_` prefix in file names.
- Size limit exception: `core/protocol.py`, one flat set of typed dicts.
- Commits: Conventional Commits.

## Docs

Index: [docs/README.md](docs/README.md).
