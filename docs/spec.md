# Spec and tests

The shared standard both hosts must pass, and the test suites. Commands: [README](../README.md#key-commands).

```mermaid
flowchart TD
  spec[spec folder] --> core[Python core]
  spec --> page[Panel page]
  core --> td[TouchDesigner host]
  core --> browser[Browser host]
  page --> td
  page --> browser
```

## spec/

| File | Content |
|---|---|
| `protocol.json` | Page messages, JSON Schema ([protocol.md](protocol.md)) |
| `actions.json`, `styles.json`, `curves.json`, `palette.json` | Tables; `generate.py` writes them into `core/spec.py` |
| `vectors/<kind>.json` | Cases shared by Python and TypeScript |
| `traces/<scenario>.json` | Event traces recorded by `record.py` from `scenarios.py` |
| `trace.py`, `observer.py` | Trace runner and what it observes |

- Curve names of `curves.json` come from `core/easing` (written by `generate.py`); little-dialkit names are kept by hand.
- 14 scenarios; input kinds `midi`, `panel`, `drop`, `history`, `follow`, `field`, `act`, `relight`, `wait`, `load`, `reconnect`.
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
| `tests/` in Pyodide | `npm run test:python` | The same suite under Node |
| Bridge | `npm run test:bridge` | 11 of the 14 traces through the browser host; not `device`, `fields`, `program` |
| `web/tests/` | `npm test` (vitest) | Page logic, adapters, browser host, weblink |
| Freshness | `npm run fresh` | Fails when a generated file differs from a fresh build |

- `fresh` rebuilds `core/spec.py`, `spec/curves.json`, `spec/traces`, `src/protocol.ts`, `panel/panel.html`.
- A bridge `reconnect` step unplugs and plugs the fake XL3.
- After the start, the page messages of each bridge step must equal the trace exactly.
- `tests/test_browser.py`: the bridge on CPython.

## CI

Workflow `.github/workflows/midimap.yml`, on every push and pull request:

| Job | Steps |
|---|---|
| `python` | `uv sync --locked`, ruff, pyright, pyrefly, pytest, `tools/version.py`, `uv build`, wheel import check |
| `pyodide` | `npm ci`, `test:python`, `test:bridge` |
| `web` | `npm ci`, `types`, `lint`, `vue-tsc`, `npm test`, `fresh` |
| `package` | `npm pack`; artifact `midimap-package` |

- Python 3.11 (TouchDesigner's version); Pyodide runs 3.14.
- Artifacts: `midimap-wheel`, `midimap-package`.

## Not covered

- Web MIDI timing and permissions.
- Adapter behaviour (step rounding, change events): vitest only, no vectors.
- TouchDesigner-only behaviour: `bindExpr`, the undo stack, renames, the 4 Hz poll.
