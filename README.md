# midimap

Maps the controls of a MIDI controller to TouchDesigner parameters: ranges, curves, pages, colors, display text and a panel.

- Built: `midimap.tox` with map file, default bindings, pages, groups, Follow, pins, curves, panel, reconnect, generic driver.
- Built: values from the panel (`Perform`, drive in `Edit`), presets and the live state, the `Actions` page.
- Built: copy and paste of selected bindings and values across presets (Ctrl+C, Ctrl+V on the panel).
- Built: a browser host without TouchDesigner (`createMidimap`); adapters for DialKit, lil-gui, Tweakpane.
- Built: the npm package `@littlevoid/midimap` ([package](docs/package.md)); a standalone `midimap.tox` ([export](docs/export.md)).
- Not done: the package is not published.
- Not checked: the browser host with a real XL3; macOS.
- Licence: MIT ([LICENSE](LICENSE)).

## Setup

- Python package: `src/midimap` (import root `midimap`); no runtime dependencies; Python 3.11 or later.
- Drop `midimap.tox` into a project; put the folder that holds `midimap/` on `sys.path` (the DATs import `midimap`).
- Follow updates: set `externaltox` to the path of `midimap/midimap.tox` ([local development](#local-development)).
- Then turn `reloadcustom` and `reloadbuiltin` off.
- XL3 ports: leave `In Port` and `Out Port` empty to find them by name ([detection](docs/device.md#port-detection)).
- `Map File` (page `Map`): default `presets/_working.map.tsv`; empty keeps the map in `table_map` only.
- A new map (empty table or file, no header) starts with the profile's default bindings.
- Other controllers: wire a profile table to input 0, a driver table to input 1.
- Targets: `<owner path below Root>:<par>`, e.g. `geo1/noise1:Amp`; `.:Par` for a par of `Root`.
- Start page `Midimap`: device, preset folder, Follow, panel.
- Other pages: `Panel`, `Map`, `Device`, `Actions`, `Controls`, `Dev` ([component](docs/component.md#pars)).
- Panel: turn `Panel Active` on (page `Midimap`), pulse `Open Panel`.
- Presets: files in `Presetfolder` (default `presets`; empty = project folder); `Live` is the state without a preset.
- Actions on buttons: drag a pulse of the `Actions` page (e.g. `Next Preset`) onto a button cell.

## Key commands

Python, in the repo root:

| Command | Effect |
|---|---|
| `uv sync` | `.venv`: the package (editable), pytest, ruff, pyright, pyrefly |
| `uv run ruff check` | Lint |
| `uv run pyright`, `uv run pyrefly check` | Type checks of the files that run without TouchDesigner (`include` of `pyproject.toml`) |
| `uv run pytest` | `tests/`; cases shared with the web port in `spec/vectors/<kind>.json` |
| `uv run --no-project python spec/record.py` | Event traces: `spec/traces` from `spec/scenarios.py` |
| `uv run --no-project python spec/generate.py` | `src/midimap/core/spec.py` and the names of `spec/curves.json` |
| `uv build` | `dist/midimap-<version>-py3-none-any.whl` and the sdist |
| `python tools/version.py` | Fails when `web/package.json` and `src/midimap/version.py` differ |
| Reload after a Python change | [saving](docs/saving.md#reload-after-a-python-change) |
| Save the toxes | [saving](docs/saving.md#saving-the-toxes) |
| Pulse `Exporttox` (page `Dev`) | Standalone `midimap.tox` in `src/midimap/dist/` (`Exportpath`; [export](docs/export.md)) |

Page, in `web/`:

| Command | Effect |
|---|---|
| `npm install` | Packages |
| `npm run types` | `src/protocol.ts` from `spec/protocol.json`; also run by `dev`, `build`, `library` |
| `npm run build` | Types, type check, `src/midimap/panel/panel.html`; then pulse `reloadsrc` on `panel/webrender` |
| `npm run dev` | Dev server on port 5183; socket passed on to `ws://127.0.0.1:9981`, fixed in `vite.config.ts` (another `Panelport` is not followed) |
| `npm run test` | vitest: the suite in `web/tests` |
| `npm run test:python`, `npm run test:bridge` | In Node: the midimap pytest suite in Pyodide; event traces through the browser host |
| `npm run lint`, `npm run format` | ESLint, Prettier over `web/` (with `src/weblink`) |
| `npm run library`, `npm pack` | The package in `web/dist/`; the tarball ([package](docs/package.md#build)) |
| `npm run library:watch` | `npm run library`, then both of its builds again on each change of `web/src` or the Python files |
| `npm run fresh` | Fails when the traces, `core/spec.py`, `spec/curves.json`, `src/protocol.ts` or `panel/panel.html` differ from a fresh build |

- Dev server page: `http://localhost:5183/panel.html?key=<Panelkey>`.
- Dev pages, linked from `http://localhost:5183/`: demo, panel, embed, fixture.
- Browser host demo: `http://localhost:5183/demo.html` (fake XL3; `?midi=web` for the device).
- `Rebuildpanel` (page `Dev` of `midimap`) runs the build and reloads the page (needs Node).
- Opening the panel without a built page starts the build and shows a loading page; a failed build shows its output there.

CI: workflow `.github/workflows/midimap.yml` runs the Python checks, both pytest runs, the bridge, the panel checks, `fresh` and both packages.

## Local development

| Working on | Setup |
|---|---|
| A TouchDesigner project | `New-Item -ItemType Junction -Path <project>\modules\midimap -Target <repo>\src\midimap`; `modules` on the project's `sys.path` |
| A web app | In `web/`: `npm link`, `npm run library:watch`; in the app: `npm link @littlevoid/midimap` |
| Headless Python | `uv pip install -e <repo>` in the app's environment |

- Git-ignore `modules/midimap` in the project.
- Ctrl+S on the midimap COMP in a project saves the project's state into `src/midimap/midimap.tox`.
- `Rebuildpanel` follows the junction to `web/` of this repo.
- Link the package again after each `npm install` in the app.
- Two copies of a peer (`lil-gui`, `tweakpane`, `dialkit`) break `instanceof`: list them in `resolve.dedupe` of the app.

## Troubleshooting

- vitest fails with "failed to find the current suite": run it from `C:\`, not `c:\`.
- `Status` `device not connected`: no XL3 port found, or the MIDI operators could not open `Inport` / `Outport`.
- `Status` `no answer from the device`: no found pair answered; replug the device or pulse `Reload`.
- Ports in use: `Inportused` / `Outportused` on page `Midimap`.
- No extension after editing several `.py` files: reload the modules ([saving](docs/saving.md#reload-after-a-python-change)).
- Ctrl+Z does nothing: steps from before an extension reload do nothing.
- An edit shows only after play: no device and a paused timeline.
- Wrong `Panelurl`: with several network adapters it takes the last address.
- `Panelport` changed by itself: another program served the port at the start ([protocol](docs/protocol.md#port)).
- An icon draws nothing: its name is not in `web/src/icons.ts`.
- No mouse wheel on the panel: `Mouse Wheel` of the `panel` COMP is off.
- Stored `Inport` / `Outport` matches no port: Windows MIDI Services can rename ports; empty both to find them by name.
- Other known issues: [behaviour](docs/behaviour.md#known-issues).

## Docs

- [Architecture](docs/architecture.md): layers, flows, data, constraints.
- [Code map](docs/code.md).
- [Ports](docs/ports.md): what `core` needs of its host, implementations, remaining files.
- [Component](docs/component.md): pars, inputs, targets.
- [Formats](docs/formats.md): profile, map, driver table.
- [Device](docs/device.md): value math, start, reconnect, drivers.
- [Mapping](docs/mapping.md): drops, groups, auto group, pins, pages, copy and paste, undo.
- [Layers](docs/layers.md): layers, holds, Shift Layer and Shift bindings, layer steps, panel toggle.
- [Panel](docs/panel.md): display, size, selection, tab bar, curve indicator, control tab, drags.
- [Protocol](docs/protocol.md): messages, panel server, other machines.
- [Web page](docs/web.md): stack, mount and transport, fixture host, look, icons.
- [Browser host](docs/browser.md): worker, ports, start, store, adapter contract.
- [Package](docs/package.md): `@littlevoid/midimap` entries, build, run-time files, publishing.
- [Web port](docs/web-port.md): options, shared steps, spike record, decisions.
- [Values](docs/values.md): modes, page input, gestures.
- [Presets](docs/presets.md): live state, files, actions, marks.
- [Renames](docs/renames.md): target renames in preset files.
- [Saving](docs/saving.md): stored data, project save, tox saves, reload.
- [Export](docs/export.md): standalone `midimap.tox`, inert copy, contents, importer, limits.
- [Terms](docs/terms.md): terms, scope, code and naming rules.
- [Behaviour](docs/behaviour.md): known behaviour, known issues.
- [Package README](web/README.md): install, use, entries, browser needs.
- [XL3 protocol](src/midimap/profiles/lcxl3.md): ports, DAW mode, identity, controls, feedback.
