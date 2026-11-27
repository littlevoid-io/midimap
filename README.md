# midimap

Maps the controls of a MIDI controller to parameters in TouchDesigner or a web app: ranges, curves, pages, layers, presets, LED and display feedback, and an editing panel.

- Built: Python core; TouchDesigner host (`midimap.tox`); browser host in Pyodide; npm package `@littlevoid/midimap` (`web/`).
- Built: drivers for the Novation Launch Control XL 3 and for any controller set up by tables.
- Not built: releases. PyPI, npm and a GitHub Release with the tox are planned.
- Not checked: the browser host with a real XL3; macOS.
- Licence: MIT ([LICENSE](LICENSE)). Changes: [CHANGELOG.md](CHANGELOG.md). Coding agents: [AGENTS.md](AGENTS.md).

```mermaid
flowchart TD
  device[MIDI controller] <--> td[TouchDesigner host]
  device <--> web[Browser host]
  td --> core[Python core]
  web --> core
  td <--> pars[Operator pars]
  web <--> app[App params]
  panel[Panel page] <--> td
```

## Setup

In a TouchDesigner 2025 project:

1. `git submodule add https://github.com/littlevoid-io/midimap.git vendor/midimap`
2. Add `./vendor/midimap/src` to `extraPaths` of `TDPyEnvManagerContext.yaml`, or put it on `sys.path` otherwise.
3. Add a Base COMP; set `externaltox` to `vendor/midimap/src/midimap/midimap.tox`; turn `reloadcustom`, `reloadbuiltin` off.
4. XL3: leave `Inport`, `Outport` empty. Other controllers: a profile on input 0, a driver table on input 1 ([formats](docs/formats.md)).
5. Turn `Panelactive` on, pulse `Panelopen`; drag parameters or operators onto the panel.

- After a clone: `git submodule update --init`.
- Update: commit and push inside `vendor/midimap`, then commit the new pointer in the project.
- Several projects on one machine: a junction `vendor/midimap` to one local clone instead.
- Projects that only use midimap: the release tox (planned; [export](docs/export.md)).
- Headless Python: `uv pip install -e <clone>`.
- Web apps: [web/README.md](web/README.md); against a clone: `npm link` ([package](docs/package.md#local-development)).

## Key commands

Python and `npm ci` in the repo root (npm workspaces `web`, `examples/web-vite`), npm scripts in `web/`:

| Command | Effect |
|---|---|
| `uv sync` | `.venv`: the package (editable), pytest, ruff, pyright, pyrefly |
| `uv run ruff check`, `uv run pyright`, `uv run pyrefly check` | Lint; type checks of the files that run without TouchDesigner |
| `uv run pytest` | Python suite ([spec](docs/spec.md#suites)) |
| `uv run --no-project python spec/generate.py`, `spec/record.py` | `core/spec.py`, `spec/curves.json`; event traces in `spec/traces` |
| `python tools/version.py` | Fails when `web/package.json` and `src/midimap/version.py` differ |
| `uv build` | Wheel and sdist in `dist/`, without the toxes |
| `npm ci` (root), `npm run dev` | Packages of both workspaces; dev server on port 5183 ([dev pages](docs/web.md#dev-pages)) |
| `npm run build` | `src/midimap/td/panel/panel.html`; then pulse `reloadsrc` on `panel/webrender` |
| `npm test`, `npm run test:python`, `npm run test:bridge` | vitest; pytest in Pyodide; traces through the browser host |
| `npm run test:package [folder]` | The tarball installed, type checked, built and started in an app outside the repo |
| `npm run lint`, `npm run format` | ESLint; Prettier |
| `npm run library`, `npm pack`, `npm run library:watch` | The package in `web/dist/` (runs `uv build`); the tarball; the package on each change |
| `npm run fresh` | Fails when a generated file differs from a fresh build |
| `npm run screenshots` | Panel images in `docs/screenshots` from the fixture host, in Chromium ([release](docs/release.md#steps)) |
| Pulse `Rebuildpanel` (page `Dev`) | `npm run build` from TouchDesigner, then reload the page (needs Node) |
| Pulse `Exporttox` (page `Dev`) | Standalone tox in `src/midimap/dist/` ([export](docs/export.md)) |

## Troubleshooting

- vitest fails with "failed to find the current suite": run it from `C:\`, not `c:\`.
- `Status` `device not connected`: no port found, or the MIDI operators could not open `Inport` / `Outport`.
- `Status` `no answer from the device`: no found pair answered; replug the device or pulse `Reload`.
- Stored `Inport` / `Outport` matches no port: Windows MIDI Services renamed it; empty both.
- No extension after editing several `.py` files: [reload the modules](docs/saving.md#reload-after-a-python-change).
- Ctrl+Z does nothing: steps from before an extension reload do nothing.
- `Panelport` changed by itself: another program served the port ([port](docs/panel-host.md#port)).
- Other known issues: [behaviour](docs/behaviour.md#known-issues).

## Docs

- Basics: [architecture](docs/architecture.md), [terms](docs/terms.md), [known behaviour](docs/behaviour.md), [data flow](docs/data-flow.html).
- TouchDesigner: [component pars](docs/component.md), [saving and reload](docs/saving.md), [saving the toxes](docs/saving-toxes.md), [tox export](docs/export.md), [panel server and window](docs/panel-host.md).
- Device: [start, detection, feedback](docs/device.md), [table formats](docs/formats.md), [value math](docs/values.md), [XL3 notes](src/midimap/devices/lcxl3/notes.md).
- New device: [method](docs/new-device.md), [probe](docs/new-device-probe.md), [dialogue](docs/new-device-dialogue.md), [profile and driver](docs/new-device-profile.md), [notes and report](docs/new-device-notes.md), [agent brief](docs/new-device-brief.md).
- Mapping: [drops, groups, Follow, copy](docs/mapping.md), [pages and pins](docs/pages.md), [layers](docs/layers.md), [actions](docs/actions.md).
- Presets: [model, recall, marks](docs/presets.md), [names](docs/preset-names.md), [target renames](docs/renames.md).
- Panel: [display, selection, lights](docs/panel.md), [edit tools](docs/panel-edit.md), [perform gestures](docs/perform.md), [protocol](docs/protocol.md), [web link](src/midimap/td/weblink/README.md).
- Web: [browser host](docs/browser.md), [adapters](docs/adapters.md), [web page](docs/web.md), [npm package](docs/package.md), [package README](web/README.md).
- Code: [ports](docs/ports.md), [core modules](docs/code.md), [host modules](docs/code-hosts.md), [spec, tests, CI](docs/spec.md).
- Release: [steps, workflow, one-time setup](docs/release.md); examples: [Vite app](examples/web-vite), [TouchDesigner](examples/touchdesigner).
