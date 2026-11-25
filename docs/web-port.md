# Web port: options

Status: spike built (`web/spike`), host not built. Plan: [PLAN.md](../PLAN.md#web). Digest of three independent reports (2026-11-24).

## Summary

- Goal: the mapper logic in a browser, with Web MIDI and DialKit / lil-gui targets, without drift from TouchDesigner.
- All three agree: Python is the reference; a rewrite in a third language (Rust, Haxe, F#) is rejected.
- All three agree: the host logic in `comp/` must move into `core` first, on every route.
- Split: run the Python files in the browser (Pyodide) or port them to TypeScript by hand.
- Recommended: shared steps 1 and 2 below; the Pyodide spike passed (see [results](#spike-results)).
- Value texts: Pyodide runs `valueText` itself; the fixture host matches it (`texts` of the vectors).

## Measured

| Item | Value |
|---|---|
| `core` + `drivers` | 35 files, 2849 lines; stdlib only (`re`, `math`, `collections`, `dataclasses`) |
| Host logic in `comp/` + `panel/` | about 4000 lines; plans, pages, edits, groups, pins, presets need TouchDesigner only through `Mapping` and `targets` |
| Tests | 637 mapper tests cover 99% of `core`; they also pass on CPython 3.14 (the Pyodide version) |
| `spec/vectors.json` | 20 keys, 251 cases, hand-written; they reach 54% of `core`; TypeScript reads 3 keys |
| Already in TypeScript | `easing.ts`, fixture host `src/dev` (about 300 lines of stand-in rules) |
| Cost per MIDI event (CPython) | input 3 µs; with states and feedback 214 µs |
| Freshness | `panel.html` rebuilds byte-identical; nothing enforces it; no CI, no hooks |

## Routes

```mermaid
flowchart TD
  spec[Spec and vectors] --> python[Python core]
  python --> td[TouchDesigner host]
  python -->|Pyodide| local[Local host]
  spec -->|hand port| ts[TS core]
  ts --> local
  local --> midi[Web MIDI]
  local --> targets[DialKit, lil-gui]
```

| | Pyodide (systems, contract) | Hand port (product) |
|---|---|---|
| Single source | All logic; nothing ported | Specs, formats, protocol, panel UI |
| New TypeScript | IO only: MIDI, storage, adapters | About 2400 lines, kept in step by hand |
| Drift guard | Same files; a hash check of the bundle | Vectors and traces recorded from Python |
| Runtime cost | 13 MB (5.4 MB brotli), cold start 2 s ([spike](#spike-results)) | None |
| Debugging | Python tracebacks only | Browser devtools |
| For a web developer | A Python runtime in the bundle; no single file | A plain npm package |
| Each later change | Once | Twice |

## Shared steps (either route)

1. Move plan, page, edit, group, pin and preset logic from `comp/` into `core`, behind ports: `Store` (rows), `Targets` (find, read, write, describe), `Files` (preset texts), `History` (undo). Done 2026-11-24: seven ports, one `core/host.py` ([ports](ports.md)), checked in TouchDesigner.
2. Move `ACTIONS`, styles and the curve name table (with the little-dialkit names) into `spec/` as data.
3. Conformance suite: vectors split by kind, event traces recorded from Python (`spec/record.py`), a check that fails on stale traces, stale `protocol.ts` or a stale `panel.html`.
4. One `panel.html` for both hosts: WebSocket in TouchDesigner, `postMessage` for the local host (iframe or popup).
5. Adapter per panel library: `params()`, `read(target)`, `write(target, value)`, `watch(changed)`; target `<panelId>:<path>`.
6. Map and presets as the same tsv texts, kept in localStorage; the app decides where files go.

## Spike results

2026-11-24, `web/spike`, Pyodide 314.0.8, on `core` as it is; XL3 driver, 58 controls bound; Chrome, localhost. Page / worker.

| Measure | Result | Pass |
|---|---|---|
| Cold start until the first event (under 5 s) | 2.05 s / 2.05 s; 10.6 s at 4x CPU throttle | Pass |
| Bundle (`dist/`) | 13.3 MB raw, 6.3 MB gzip, 5.4 MB brotli; `mapper.zip` 59 KB | - |
| `receive` at 1 kHz for 60 s, p99 (under 1 ms) | 60 / 65 µs; median 15 µs; max 0.40 / 0.81 ms | Pass |
| Flush per animation frame (states, feedback) | median 1.3 / 1.4 ms, p99 2.1 ms | - |
| `file://` | Fails: module script and `fetch` blocked from origin `null` | Server needed |
| pytest inside Pyodide (Node) | 638 of 638 pass, same ids as CPython | Pass |
| Web MIDI with SysEx | Works on the XL3, also with TouchDesigner open: both receive input, the last sender sets the device (owner, 2026-11-24) | Pass |

- Python 3.14.2 in Pyodide: `core`, `drivers` and the tests needed no change.
- Start time is the runtime (1.95 s); sources unpack in 16 ms, host in 70 ms.
- 638 tests: 433 in `core`/`drivers` files, 205 reach `comp`/`panel` through stand-ins.
- No Python GC collection ran during either benchmark (`gc.callbacks`).
- A flush takes 8% of a 60 Hz frame: run the session in a worker.
- Web MIDI is not available in workers: the page forwards messages to the worker.
- A server needs `application/wasm` for `.wasm` and a JS type for `.mjs`; nothing else.
- COOP/COEP only sharpen `performance.now()` to 5 µs for the benchmark.

In `web/spike/`:

| Command | Effect |
|---|---|
| `npm ci`, `npm run build` | `dist/`: page, worker, `pyodide/`, `mapper.zip`; size table |
| `npm run preview` | `http://localhost:5191/`; `?thread=worker`, `?bench=60` |
| `npm run test:python` | Mapper pytest suite in Pyodide; pytest from Pyodide's CDN, test time only |

## Decisions (owner)

| Question | Options | Recommendation |
|---|---|---|
| Route | Pyodide; hand port | Pyodide: the spike passed; real device open |
| Pyodide files in git | Commit (10+ MB per upgrade); build on install | Build on install (owner); the spike does |
| Who uses the web build | Own projects; public npm users | Own projects first: runtime size matters less |
| Repo for `web/` (Q12) | Stay; split | Stay: core, spec and web change in one commit |
| Values on the web | Mapper presets; little-dialkit versions | Open |
| Binding curve and DialKit slider curve | Independent; linked | Independent: 24 mapper curves have no DialKit name |
| CI or pre-commit for the checks | None today | A cross-platform pre-commit script, CI in the library repo |

## Rejected

| Option | Reason |
|---|---|
| Rust core as WASM and a Python extension | Rewrite; native module in TouchDesigner; breaks module reload |
| Python to JS transpilers (Transcrypt, own) | Tuple equality, `Counter`, `_replace`, `\Z` break or drift silently |
| TypeScript core run inside TouchDesigner | Needs a native JS runtime, or the Web Render TOP in the event path |
| MicroPython in WASM | A Python 3.4 dialect: a second variant of `core` |

## Not covered by any route

- Web MIDI timing and permissions (not tested).
- Adapter behaviour: step rounding, change events on a programmatic set, lil-gui ranges from private fields.
- TouchDesigner-only behaviour: `bindExpr`, the undo stack, renames, the 4 Hz poll.
