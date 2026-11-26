# mapper

Maps the controls of a MIDI controller to TouchDesigner parameters: ranges, curves, pages, colors, display text and a panel.

- Built: `mapper.tox` with map file, default bindings, pages, groups, Follow, pins, curves, panel, reconnect, generic driver.
- Built: values from the panel (`Perform`, drive in `Edit`), presets and the live state, the `Actions` page.
- Built: copy and paste of selected bindings and values across presets (Ctrl+C, Ctrl+V on the panel).
- Built 2026-11-25: a browser host without TouchDesigner (`createMapper`); not checked with a real XL3.
- Built 2026-11-25: DialKit and lil-gui adapters, Tweakpane 2026-11-26; the npm package `@littlevoid/midimap`, not published ([package](docs/package.md)).

## Setup

- Drop `mapper.tox` into a project that has `/littlelib`.
- Follow library updates: set `externaltox` to `op.LITTLELIB.fileFolder + '/midi/mapper/mapper.tox'`.
- Then turn `reloadcustom` and `reloadbuiltin` off.
- XL3 ports: leave `In Port` and `Out Port` empty to find them by name ([detection](docs/device.md#port-detection)).
- Set `Map File` to a tsv of the project; empty keeps the map in `table_map`.
- A new map (empty table or file, no header) starts with the profile's default bindings.
- Other controllers: wire a profile table to input 0, a driver table to input 1.
- Targets: `<owner path below Root>:<par>`, e.g. `geo1/noise1:Amp`; `.:Par` for a par of `Root`.
- Start page `Mapper`: device, map file, preset folder, Follow, panel; more on `Panel`, `Map`, `Device`.
- Panel: turn `Panel Active` on (page `Mapper`), pulse `Open Panel`.
- Presets: files in `Presetfolder` (default `presets`; empty = project folder); `Live` is the state without a preset.
- Actions on buttons: drag a pulse of the `Actions` page (e.g. `Next Preset`) onto a button cell.

## Key commands

- Python checks: root [README](../../../../README.md#key-commands).
- Python tests: `modules/littlelib/tests/test_mapper_*.py`; cases shared with the web port in `spec/vectors/<kind>.json`.
- Event traces: `uv run --no-project python modules/littlelib/midi/mapper/spec/record.py` writes `spec/traces` from `spec/scenarios.py`.
- Spec tables: `uv run --no-project python modules/littlelib/midi/mapper/spec/generate.py` writes `core/spec.py` and the names of `spec/curves.json`.
- Reload after a Python change: [saving](docs/saving.md#reload-after-a-python-change).
- Save the toxes: [saving](docs/saving.md#saving-the-toxes).
- Standalone `midimap.tox` (no littlelib, no files), pulse `Exporttox` on page `Dev`: writes `dist/midimap.tox` ([export](docs/export.md)).

Page, in `web/`:

| Command | Effect |
|---|---|
| `npm install` | Packages |
| `npm run types` | `src/protocol.ts` from `spec/protocol.json`; also run by `dev`, `build`, `library` |
| `npm run build` | Types, type check, `panel/panel.html`; then pulse `reloadsrc` on `panel/webrender` |
| `npm run dev` | Dev server on port 5183; socket passed on to `Panelport` (9981) |
| `npm run test` | vitest: vector messages against the schema, drag edits, browser host, the web link (`utils/weblink`) |
| `npm run test:python`, `npm run test:bridge` | In Node: the mapper pytest suite in Pyodide; event traces through the browser host |
| `npm run lint`, `npm run format` | ESLint, Prettier |
| `npm run library`, `npm pack` | The package in `web/dist/`; the tarball ([package](docs/package.md#build)) |
| `npm run fresh` | Fails when the traces, `core/spec.py`, `spec/curves.json`, `src/protocol.ts` or `panel/panel.html` differ from a fresh build; CI: workflow `mapper.yml` |

- Dev server page: `http://localhost:5183/panel.html?key=<Panelkey>`.
- Dev pages, linked from `http://localhost:5183/`: demo, panel, embed, fixture.
- Browser host demo: `http://localhost:5183/demo.html` (fake XL3; `?midi=web` for the device).
- `Rebuildpanel` (page `Dev` of `mapper`) runs the build and reloads the page (needs Node).
- Opening the panel without a built page starts the build and shows a loading page; a failed build shows its output there.

## Troubleshooting

- vitest fails with "failed to find the current suite": run it from `C:\`, not `c:\`.
- `prettier --check` lists every file on Windows: CRLF in the checkout, Prettier writes LF.
- `Status` `device not connected`: no XL3 port found, or the MIDI operators could not open `Inport` / `Outport`.
- `Status` `no answer from the device`: no found pair answered; replug the device or pulse `Reload`.
- Ports in use: `Inportused` / `Outportused` on page `Mapper`.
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
