# Development

Setup of a clone, key commands, checks and troubleshooting for contributors. Use: [README](../README.md). Agent rules: [AGENTS.md](../AGENTS.md).

## Status

- Built: Python core; TouchDesigner host (`midimap.tox`); browser host in Pyodide; npm package `@littlevoid/midimap` (`web/`).
- Built: drivers for the Launch Control XL 3 and the MiniLab 3, and the table driver for any controller.
- Not released yet: PyPI, npm and a GitHub Release with the tox ([release.md](release.md)).
- Not checked: the browser host with a real XL3; macOS.
- Licence: MIT ([LICENSE](../LICENSE)). Changes: [CHANGELOG.md](../CHANGELOG.md).

## Setup

In a TouchDesigner 2025 project, as a submodule:

1. `git submodule add https://github.com/littlevoid-io/midimap.git vendor/midimap`
2. Add `./vendor/midimap/src` to `extraPaths` of `TDPyEnvManagerContext.yaml`, or put it on `sys.path` otherwise.
3. Add a Base COMP; set `externaltox` to `vendor/midimap/src/midimap/midimap.tox`; turn `reloadcustom`, `reloadbuiltin` off.
4. Leave `Driver` at `auto` and `Inport`, `Outport` empty: a known device is found by its port names.
5. Pulse `Panelopen`; drag parameters or operators onto the panel.

- `externaltox` as an expression, independent of the working folder: [TouchDesigner example](../examples/touchdesigner/README.md#submodule).
- Another controller: a device folder ([new-device.md](new-device.md)), or tables on `in_profile`, `in_driver` ([formats](formats.md)).
- After a clone: `git submodule update --init`.
- Update: commit and push inside `vendor/midimap`, then commit the new pointer in the project.
- Several projects on one machine: a junction `vendor/midimap` to one local clone instead.
- Projects that only use Midimap: the release tox ([export](export.md)).
- The clone itself: `uv sync` (Python), `npm ci` in the repo root (npm workspaces `web`, `examples/web-vite`).
- Headless Python: `uv pip install -e <clone>`.
- Web apps against a clone: `npm link` ([package](package.md#local-development)).

## Key commands

Python and `npm ci` in the repo root, npm scripts in `web/` (or `-w web` from the root):

| Command | Effect |
|---|---|
| `uv sync` | `.venv`: the package (editable), pytest, ruff, pyright, pyrefly |
| `uv run ruff check`, `uv run pyright`, `uv run pyrefly check` | Lint; type checks of the files that run without TouchDesigner |
| `uv run pytest` | Python suite ([spec](spec.md#suites)) |
| `uv run --no-project python spec/generate.py`, `spec/record.py` | `core/spec.py`, `spec/curves.json`; event traces in `spec/traces` |
| `python tools/version.py` | Fails when `web/package.json` and `src/midimap/version.py` differ |
| `uv build`, `python tools/distcheck.py` | Wheel and sdist in `dist/`, without the toxes; their contents checked |
| `uv run python -m tools.profilecheck <profile>` | A device profile checked ([new device](new-device.md#step-8-checks-and-done)) |
| `npm run dev` | Dev server on port 5183 ([dev pages](web.md#dev-pages)) |
| `npm run build` | `src/midimap/td/panel/panel.html`; then pulse `reloadsrc` on `panel/webrender` |
| `npm test`, `npm run test:python`, `npm run test:bridge` | vitest; pytest in Pyodide; traces through the browser host |
| `npm run test:package [folder]` | The tarball installed, type checked, built and started in an app outside the repo |
| `npm run lint`, `npm run format` | ESLint; Prettier |
| `npm run library`, `npm pack`, `npm run library:watch` | The package in `web/dist/` (runs `uv build`); the tarball; the package on each change |
| `npm run fresh` | Fails when a generated file differs from a fresh build |
| `npm run screenshots` | Panel images in `docs/screenshots` from the fixture host, `devices/<id>.png` per device folder, in Chromium ([release](release.md#steps)) |
| At the root: `npm test`, `npm run check`, `npm run screenshots`, `npm run export`, `npm run release` | Both test suites; lint and type checks; the images; the release tox without an open project; a release ([release](release.md#steps)) |
| `python tools/toxcheck.py` | Fails when a tox holds project state ([saving the toxes](saving-toxes.md#check)) |
| Pulse `Rebuildpanel` (page `Dev`) | `npm run build` from TouchDesigner, then reload the page (needs Node) |
| Pulse `Exporttox` (page `Dev`) | Standalone tox in `src/midimap/dist/` ([export](export.md)) |

## Checks

- After a Python change: `uv run ruff check`, `uv run pyright`, `uv run pyrefly check`, `uv run pytest`.
- After a web change, in `web/`: `npm run lint`, `npx vue-tsc --noEmit`, `npm test`, `npm run fresh`.
- Type checks cover the files that run without TouchDesigner (`include` of `pyproject.toml`).
- CI runs them on every push ([spec](spec.md#ci)); `tools/toxcheck.py` runs locally only.

## Reload after a Python change

- Remove the `midimap*` entries from `sys.modules`.
- Force-cook the `.py` DATs of `midimap` and `panel`; pulse `reinitextensions` on both.
- Use the extensions in a later call. New pars: `MidimapExt.Build`; to move a page, rename the page object first.
- Editing a `.py` file re-syncs its DAT and rebuilds the extension with the loaded modules; the auto group is lost.

## Troubleshooting

- vitest fails with "failed to find the current suite": run it from `C:\`, not `c:\`.
- No extension after editing several `.py` files: an import of a name the loaded modules lack; reload the modules (above).
- A stale constant under an expression par (seen on `Exportpath`): set `val = ''`, then restore the expression and `ParMode.EXPRESSION`.
- `uv run` warns that `VIRTUAL_ENV` does not match inside a parent project's venv: harmless; unset it.

## Toxes and releases

- Save `midimap.tox` and `panel.tox` from a default state only: [saving-toxes.md](saving-toxes.md).
- Release steps, workflow and one-time setup: [release.md](release.md).
