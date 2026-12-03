# Development

Midimap is developed inside a TouchDesigner project, as a git submodule, so the COMP runs from source while you edit. The Python core needs no TouchDesigner: most work is checked with pytest and vitest, and shared test vectors keep the TouchDesigner and browser hosts in step.

See also: [release.md](release.md), agent rules ([AGENTS.md](../../AGENTS.md)).

## Setup

1. In a TouchDesigner 2025 project: `git submodule add https://github.com/littlevoid-io/midimap.git vendor/midimap`
2. Put `./vendor/midimap/src` on the Python path (`extraPaths` of `TDPyEnvManagerContext.yaml`).
3. Add a Base COMP with `externaltox` `vendor/midimap/src/midimap/midimap.tox`; turn `reloadcustom` and `reloadbuiltin` off.
4. In `vendor/midimap`: `uv sync`, then `npm ci`.

- Commit and push inside `vendor/midimap` first, then commit the new pointer in the project.
- Several projects on one machine can share one clone through a junction at `vendor/midimap`.
- Without TouchDesigner: `uv pip install -e <clone>`. Web apps against a clone: [browser-host.md](browser-host.md#local-development).

## Commands

Scripts are listed in [package.json](../../package.json) and [web/package.json](../../web/package.json). Python and `npm ci` run in the repo root, npm scripts in `web/`.

| When | Run |
|---|---|
| After a Python change | `uv run ruff check`, `uv run pyright`, `uv run pyrefly check`, `uv run pytest` |
| After a web change | `npm run lint`, `npx vue-tsc --noEmit`, `npm test`, `npm run fresh` |
| To work on the panel | `npm run dev` ([dev pages](panel-page.md#dev-pages)) |
| To make or renew the panel's TLS certificate | `npm run certificate` (`Panelsecure` runs it when none is there) |
| To put the panel into TouchDesigner | `npm run build`, or pulse `Rebuildpanel` (page `Dev`) |
| After a change of a spec or scenario | `uv run --no-project python spec/generate.py`, `spec/record.py` |
| For a new device profile | `uv run python -m tools.profilecheck <profile>` |

- `npm run fresh` fails when a generated file (spec, traces, `protocol.ts`, `panel.html`) differs from a fresh build.
- CI runs the same checks on every push ([midimap.yml](../../.github/workflows/midimap.yml)): Python 3.11 there, 3.14 in Pyodide.

## Reload after a Python change

1. Remove the `midimap*` entries from `sys.modules`.
2. Force-cook the `.py` DATs of `midimap` and `panel`.
3. Pulse `reinitextensions` on both; use the extensions in a later call, not the same one.

- New pars need `MidimapExt.Build`; to move a page, rename the page object first.
- Editing one `.py` file re-syncs its DAT and rebuilds the extension with the old modules; the auto group is lost.

## Tests

- `uv run pytest`: the core, drivers and browser host, with stand-ins for the TouchDesigner parts ([tests/rig.py](../../tests/rig.py)).
- `npm run test:python`: the same suite inside Pyodide.
- `npm run test:bridge`: recorded event traces replayed through the browser host; its page messages must match.
- `npm test`: page logic, adapters, browser host, web link, the Vite plugin.
- `npm run test:package`: the tarball installed, built and started in an app outside the repo.
- `spec/vectors/` holds cases both Python and TypeScript must pass; `spec/traces/` holds recorded sessions.
- Behaviour of both hosts gets a vector first; a `test_*.py` only for what no vector covers.
- Untested: TouchDesigner-only behaviour (binds, undo stack, renames), Web MIDI itself, Vue components and gestures.

## Troubleshooting

- vitest fails with "failed to find the current suite": run it from `C:\`, not `c:\`.
- No extension after editing several `.py` files: the loaded modules lack a new name; reload the modules.
- A stale constant under an expression par: set `val = ''`, then restore the expression and `ParMode.EXPRESSION`.
- `uv run` warns that `VIRTUAL_ENV` does not match inside a parent project's venv: harmless.
- Renaming a custom par in the TouchDesigner dialog can crash: make a new par, copy the value, destroy the old.
