# Spec and tests

The shared standard both hosts must pass, and the test suites. How the spec feeds both hosts: [architecture](architecture.md#flows). Commands: [development](development.md#key-commands).

## spec/

| File | Content |
|---|---|
| `protocol.json` | Page messages, JSON Schema, `protocolVersion` ([protocol.md](protocol.md)) |
| `actions.json`, `styles.json`, `curves.json`, `palette.json` | Tables; `generate.py` writes them into `core/spec.py` |
| `vectors/<kind>.json` | Cases shared by Python and TypeScript |
| `traces/<scenario>.json` | Event traces recorded by `record.py` from `scenarios.py` |
| `trace.py`, `observer.py` | Trace runner and what it observes |

- Curve names of `curves.json` come from `core/easing` (written by `generate.py`); little-dialkit names are kept by hand.
- 16 scenarios; input kinds `midi`, `panel`, `drop`, `history`, `follow`, `field`, `act`, `relight`, `wait`, `load`, `reconnect`.
- `spec/record.py` puts the repo root and `src` on `sys.path`.

## Vectors

- Kinds: values, curves, texts, session, XL3 bytes, titles, auto-map, shifts, paste, edits, snapshot, bindings, preview, messages.
- Preset kinds: `presetValues`, `presetDiffers`, `presetNames`, `presetSteps`, `presetRenames`.
- `session`: a case has `bindings`, `values` and `steps`; a binding lists only cells unlike `binding()` of `tests/helpers.py`.
- A step: `input` (control, value, relative) or `drive` (control, position).
- A step may add `set` (values first), `results`, `pickup`.
- A result: `[target, value]` a write, `[name]` an action; writes update `values`.

## Suites

| Suite | Runs | Covers |
|---|---|---|
| `tests/` (`test_<topic>.py`) | `uv run pytest`, CPython | `core`, `drivers`, `browser`, host parts through stand-ins, vectors, traces |
| `tests/` in Pyodide | `npm run test:python` | The suite under Node, without the TouchDesigner-only files |
| Bridge | `npm run test:bridge` | 11 of the 16 traces through the browser host (not `device`, `fields`, `program`, `tables`, `minilab`: inputs of a host program, or a device other than the fake XL3); a device of tables only; the automatic device of an app device folder |
| `web/tests/` | `npm test` (vitest) | Page logic, adapters, browser host, weblink, files of `midimap.zip` and the Vite plugin |
| Package | `npm run test:package [folder]` | Tarball installed outside the repo: exports, types, app build, Pyodide start |
| Freshness | `npm run fresh` | Fails when a generated file differs from a fresh build |

- Host rig: `tests/rig.py`, the core host on the ports in memory; `Desk`, `World` build on it.
- Session rules: vectors (`session`) first; a `test_*.py` only for what no vector covers.
- TouchDesigner-only files (`comp`, `panel`, `base`, `weblink`, `export`): listed in `web/scripts/pytest.ts`.
- A name there that is no file of `tests/` stops `test:python`.
- `test:package` folder: default `<temp>/midimap-consumer`, emptied first; refused inside the repo.
- `fresh` rebuilds `core/spec.py`, `spec/curves.json`, `spec/traces`, `src/protocol.ts`, `td/panel/panel.html`.
- A bridge `reconnect` step unplugs and plugs the fake XL3.
- After the start, the page messages of each bridge step must equal the trace exactly.
- `tests/test_browser.py`: the bridge on CPython.

## CI

Workflow `.github/workflows/midimap.yml`, on every push and pull request:

| Job | Steps |
|---|---|
| `python` | `uv sync --locked`, ruff, pyright, pyrefly, pytest, `tools/version.py`, `uv build`, `tools/distcheck.py`, wheel import check |
| `pyodide` | `npm ci` (root), `test:python`, `test:bridge` |
| `web` | `npm ci` (root), `types`, `lint`, `vue-tsc`, `npm test` (needs `uv`), `fresh` |
| `package` | `npm pack` (needs `uv`), example build, `test:package`, publint, attw; artifact `midimap-package` |
| `screenshots` | `npm run screenshots -- --check` in Chromium; artifact `screenshots` ([release](development.md#release)) |

- Python 3.11 (TouchDesigner's version); Pyodide runs 3.14.
- Artifacts: `midimap-wheel`, `midimap-package`.

## Not covered

- Web MIDI timing and permissions.
- Port names on macOS and Linux: no recordings of the device yet.
- Vue components and gestures: checked in the browser, not in vitest.
- Adapter behaviour (step rounding, change events): vitest only, no vectors.
- TouchDesigner-only behaviour: `bindExpr`, the undo stack, renames, the 4 Hz poll.
