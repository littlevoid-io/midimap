# Development

Setup of a clone, key commands, checks and troubleshooting for contributors. Use: [README](../README.md). Agent rules: [AGENTS.md](../AGENTS.md).

## Status

- Built: Python core; TouchDesigner host (`midimap.tox`); browser host in Pyodide; npm package `@littlevoid/midimap` (`web/`).
- Built: drivers for the Launch Control XL 3 and the MiniLab 3, and the table driver for any controller.
- Not released yet: PyPI, npm and a GitHub Release with the tox ([release](#release)).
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
| `npm run screenshots` | Panel images in `docs/screenshots` from the fixture host, `devices/<id>.png` per device folder, in Chromium ([release](#release)) |
| At the root: `npm test`, `npm run check`, `npm run screenshots`, `npm run export`, `npm run release` | Both test suites; lint and type checks; the images; the release tox without an open project; a release ([release](#release)) |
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

## Toxes

- Save `midimap.tox` and `panel.tox` from a default state only: [saving-toxes.md](saving-toxes.md).

## Release

Steps: [README](../README.md#release). `npm run release` (release-it, `.release-it.js`) does, in order:

| Stage | Does |
|---|---|
| Checks | `tools/version.py`, `tools/toxcheck.py`, ruff, pytest, vitest, `npm run fresh`, `npm run screenshots` |
| Bump | `web/package.json`, `package-lock.json` (bumper); `version.py`, `CHANGELOG.md` heading (`tools/bump.py`) |
| Commit, tag | `chore: release v<version>`, tag `v<version>`; nothing pushed yet |
| Export | `tools/exporttox.py`: TouchDesigner opens `dev/release.toe`, writes `src/midimap/dist/midimap.tox`, quits |
| Draft | `gh release create v<version> --draft` with `midimap.tox` |
| Push | Branch and tag: workflow `release` adds wheel, sdist and tarball to the draft |

- Changed screenshots leave the tree dirty: release-it stops; review and commit the images, run again.
- `-- --dry-run` shows the steps without changes; `-- --no-increment` releases the version as it is.
- The export passes only with `Build` the release commit: no `+dirty`, no key, no absolute path.
- Export failed after the commit: fix, `npm run export`, then the `gh` and `git push` lines of `.release-it.js` by hand.
- TouchDesigner is found in `C:/Program Files/Derivative` or `/Applications` (macOS: not tested); else set `TOUCHDESIGNER`.
- The export quits TouchDesigner when the tox is written: about 10 s, nearly all of it the start.
- `dev/release.toe`: one Execute DAT on `dev/release.py`; opened by hand it does nothing. Change it in TouchDesigner.
- It loads `midimap.tox` with `Active` and `Panelactive` off in the frame of the load: no port opens.
- A bump outside the example's range (`^0.1.0`): set `@littlevoid/midimap` in `examples/web-vite/package.json` first.

Workflow `.github/workflows/release.yml`, on a tag `v*` or by hand (on a branch: build and draft only):

| Job | Does | Needs |
|---|---|---|
| `build` | `tools/version.py`, `tools/tag.py`, `uv build`, `tools/distcheck.py`, `npm pack`, publint, attw | - |
| `release` | Adds the built files to the draft; warning without `midimap.tox` | `contents: write` |
| `npm` | `npm publish <tarball>`: public, provenance | Environment `npm`, `id-token: write` |
| `pypi` | `pypa/gh-action-pypi-publish`: wheel, sdist, attestations | Environment `pypi`, `id-token: write` |
| `screenshots` | `npm run screenshots -- --check` on Linux: by name only; gates nothing | - |

- Nothing reaches a registry without the approval of environment `npm` or `pypi`; a waiting job fails after 30 days.
- PyPI waits for the organisation's approval on PyPI: leave `pypi` unapproved until then.
- A failed publish job: re-run it from the run page. A published release is never changed.
- Chromium rasterises text on Linux unlike on Windows or macOS; same machine, same Chromium: identical bytes.
- PyPI readme: `README.md` with links made absolute at the tag; check: `uv build`, `uvx twine check --strict dist/*`.

One-time setup by the owner, before the first release:

- Make the repo public: npm provenance and the README links need it.
- GitHub, Settings, Environments: `npm` and `pypi`, each with required reviewers; deployment tags `v*` only.
- PyPI, Publishing: pending publisher, project `midimap`, owner `littlevoid-io`, repo `midimap`, workflow `release.yml`, environment `pypi`.
- First npm version by hand from `web/`: `npm login`, `npm publish --provenance=false`; reject the `npm` job of that run.
- Then npm, package settings: Trusted Publisher (GitHub Actions, `littlevoid-io`, `midimap`, `release.yml`, environment `npm`).
- Then npm, package settings: require 2FA and disallow tokens.
