# Agent guide

Setup, commands and troubleshooting: [README.md](README.md). Docs index: [README](README.md#docs).

## What it is

- A MIDI controller mapping library: controls of a device bound to parameters, with pages, layers, presets and a panel.
- One Python core (`src/midimap/core`, `drivers`) runs in two hosts: TouchDesigner and a browser (Pyodide).
- TouchDesigner host: `src/midimap/td/` (`midimap.py`, callbacks, `comp/`, `panel/`, `base/`, `weblink/`, `export/`).
- Its tox stays at `src/midimap/midimap.tox`: the path consumers load (`externaltox`), beside `devices/` of `Profile`.
- Browser host: `src/midimap/browser/` in a worker, the npm package `@littlevoid/midimap` in `web/`.
- The panel page (Vue, `web/src`) serves both: `panel.html` in TouchDesigner, `mountPanel` in web apps.
- The Python package has no runtime dependencies; Python 3.11 or later (TouchDesigner's version).

## Concepts

- Terms: [docs/terms.md](docs/terms.md).
- Map rows bind a control to a target per page and layer ([formats](docs/formats.md#map)).
- Every edit is a `Plan` (map before and after), applied by `Undo.commit` as one undo step.
- `Host.apply` is the one write path for values and actions ([values](docs/values.md#write-path)).
- `core` reaches its host through seven ports ([ports](docs/ports.md)).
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
- `.tox` files are binary: change them in TouchDesigner, then save from a default state ([saving](docs/saving.md#saving-the-toxes)).
- No aliases or migration code for renamed pars, files or targets.
- A custom par is never renamed in TouchDesigner: new par, value copied, old par destroyed (the rename dialog can crash).
- The version lives in `src/midimap/version.py` and `web/package.json`; change both (`tools/version.py`).

## Architecture

- Layers, flows, data and decisions: [docs/architecture.md](docs/architecture.md).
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
| `src/midimap/td/comp`, `td/midimap.py`, `td/*exec_*.py`, `td/*_callbacks.py` | TouchDesigner host of the COMP ([code-hosts.md](docs/code-hosts.md)) |
| `src/midimap/td/panel`, `td/weblink` | Panel COMP, panel server, web link |
| `src/midimap/td/base` | TouchDesigner helpers: extension base, pars, TD globals, threads |
| `src/midimap/td/export` | Standalone tox export ([export.md](docs/export.md)) |
| `src/midimap/browser` | Browser host ports and bridge (Python) |
| `src/midimap/devices` | One folder per device: profile, notes, driver table, driver module; the catalog, the loader of project device folders |
| `spec/` | Protocol schema, tables, vectors, traces ([spec.md](docs/spec.md)) |
| `tests/` | pytest suite |
| `web/src` | Panel page, browser host (`host/`), adapters (`adapters/`), dev pages (`dev/`) |
| `web/build`, `web/scripts`, `web/tests` | Package build, test runners and `fresh`, vitest suite |
| `web/scripts/screenshots.ts`, `screenshots/` | `docs/screenshots` from the fixture host in Playwright; the shot list is `shots.ts` |
| `tools/version.py` | Version check |
| `tools/tag.py`, `tools/distcheck.py` | Release tag of the version; no tox in the wheel and sdist, run-time files in the wheel |
| `tools/toxcheck.py`, `tools/hooks` | Project state in the toxes (local only); opt-in git hooks running it ([saving-toxes](docs/saving-toxes.md#check)) |
| `.github/workflows/midimap.yml` | CI |
| `.github/workflows/release.yml` | Draft release, npm and PyPI by trusted publishing ([release.md](docs/release.md)) |
| `examples/` | A Vite app with the npm package; a TouchDesigner project with the tox |

## Working conventions

- After a Python change: `uv run ruff check`, `uv run pyright`, `uv run pyrefly check`, `uv run pytest`.
- After a web change, in `web/`: `npm run lint`, `npx vue-tsc --noEmit`, `npm test`, `npm run fresh`.
- Install npm packages in the root (`npm ci`); a package path in code resolves through Node, never `node_modules/...`.
- Type checks cover the files that run without TouchDesigner (`include` of `pyproject.toml`).
- Reload in TouchDesigner after a Python change: [saving](docs/saving.md#reload-after-a-python-change).
- Docs: README of about 80 lines; `docs/<topic>.md` of about 100 lines, bullets and tables; each fact in one file.
- Par names: group prefix + label, no spaces, one capital, no abbreviations (`Panelmode`, `Followselection`).
- Prefixes: `Panel` (the panel), `Follow` (the auto group). Toggles name what is on; pulses start with a verb.
- Action pulses keep names from their action id (`Presetnext` for `preset.next`).
- Help texts name inputs (`in_profile`, `in_driver`), never an index or a device model.
- No `midimap_` prefix in file names.
- Size limit exception: `core/protocol.py`, one flat set of typed dicts.
- Commits: Conventional Commits.
