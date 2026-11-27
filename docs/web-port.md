# Web port: options

Status: steps 1 to 7 and the browser host built by 2026-11-25 ([browser.md](browser.md), [package.md](package.md)); the package is not published. Plan: [PLAN.md](../PLAN.md#web-port). Digest of three independent reports (2026-11-24).

## Summary

- Goal: the midimap logic in a browser, with Web MIDI and DialKit / lil-gui targets, without drift from TouchDesigner.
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
| Tests | 637 Python tests cover 99% of `core`; they also pass on CPython 3.14 (the Pyodide version) |
| `spec/vectors/` | 20 files, 261 cases, hand-written; they reach 54% of `core`; TypeScript reads 3 kinds |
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
2. Move `ACTIONS`, styles and the curve name table (with the little-dialkit names) into `spec/` as data. Done 2026-11-25: `spec/*.json`, generated into `core/spec.py` by `spec/generate.py`; TypeScript imports the JSON; curve names come from `core/easing` (`utils/easing` until 2026-11-26).
3. Conformance suite: vectors split by kind, event traces recorded from Python (`spec/record.py`), a check that fails on stale traces, stale `protocol.ts` or a stale `panel.html`. Done 2026-11-25: `spec/vectors/`, `spec/traces/`, `npm run fresh`, workflow `midimap.yml` (green on GitHub 2026-11-26).
4. Panel as one component, `mountPanel(element, transport, options?)`: `panel.html` is a shell with the socket transport; a web app mounts it in its page with a transport to the worker. Done 2026-11-25 ([mount](web.md#mount)): shadow root by default, `page: true` in TouchDesigner; TouchDesigner check pending; library build in the package (step 7).
5. Adapter per panel library: `params()`, `read(target)`, `write(target, value)`, `watch(changed)`, `open(owner)`. Done 2026-11-25: plain object, little-dialkit, lil-gui (`web/src/adapters/`; [adapter contract](browser.md#adapter-contract)).
   - Target `<owner>:<name>`; the plan said `<panelId>:<path>` (open).
   - Assigning: rows Alt-dragged onto the panel, the active folder as the followed owner, `midimap.bind(targets, control)`.
6. Map and presets as the same tsv texts in a Zustand vanilla store with `persist`: localStorage by default, the app swaps the storage. Done 2026-11-25 with the browser host ([store](browser.md#store)).
7. One npm package built in CI: `createMidimap`, `mountPanel`, adapters as subpath exports, a Vite plugin that serves and emits the worker, Pyodide and `midimap.zip`. Done 2026-11-25: `@littlevoid/midimap` 0.1.0, packed, not published ([package.md](package.md)); CI job `package` green 2026-11-26.

Diagram of both hosts and the build: [data-flow.html](data-flow.html).

## Spike results

Record of 2026-11-24, `web/spike` (removed 2026-11-25; its pytest runner is `npm run test:python` in `web/`), Pyodide 314.0.8, on `core` as it was; XL3 driver, 58 controls bound; Chrome, localhost. Page / worker.

| Measure | Result | Pass |
|---|---|---|
| Cold start until the first event (under 5 s) | 2.05 s / 2.05 s; 10.6 s at 4x CPU throttle | Pass |
| Bundle (`dist/`) | 13.3 MB raw, 6.3 MB gzip, 5.4 MB brotli; Python zip 59 KB | - |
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
- Browser host: [demo and tests](browser.md#demo-and-tests), [start times](browser.md#start).

## Decisions (owner)

| Question | Options | Recommendation |
|---|---|---|
| Route | Pyodide; hand port | Pyodide: the spike passed; real device open |
| Pyodide files in git | Commit (10+ MB per upgrade); build on install | Build on install (owner); the Vite plugin `midimap()` does |
| Who uses the web build | Own projects; public npm users | Own projects first: runtime size matters less |
| Repo for `web/` (Q12) | Stay; split | Stay: core, spec and web change in one commit |
| Values on the web | midimap presets; little-dialkit versions | midimap presets; little-dialkit is a target (owner, 2026-11-24) |
| Binding curve and DialKit slider curve | Independent; linked | Independent: 24 midimap curves have no DialKit name |
| CI or pre-commit for the checks | None today | CI (owner, 2026-11-24) |
| Panel form | Component with shells; separate document; both | Component with shells (owner, 2026-11-25) |
| Stores on the web | Zustand vanilla; Pinia; none | Zustand vanilla with `persist`; undo stays in Python (owner, 2026-11-25) |
| Packaging | npm package with Vite plugin; static bundle; git dependency | npm package with Vite plugin (owner, 2026-11-25) |
| Package name | `midimap`; `midibind`; `little-midimap` | `midimap`, as `@littlevoid/midimap`; free on npm (scoped) and PyPI (owner, 2026-11-25) |
| Home | td-littlelib; own repo | Local for now; own repo later (owner, 2026-11-25) |
| Tox without external files | Unsynced DATs; zip in the tox | Zip in the VFS of the COMP with an importer ([spikes](#spikes-2026-11-25)) |
| Two hosts on one device | Ignore; warn; arbitrate | Warn in the status bar (owner, 2026-11-25) |
| Standalone tox build | By hand; export script run in TouchDesigner | Export script: bakes `midimap` and the Python modules it imports into a copy (owner, 2026-11-25); built 2026-11-26 ([export](export.md)) |

## Spikes (2026-11-25)

TouchDesigner 2025.33230; temporary operators, removed afterwards.

| Question | Result |
|---|---|
| Import a package from a zip in `COMP.vfs` | Works through a `sys.meta_path` finder over the zip bytes; 20 ms setup and first import |
| `zipimport` on a `vfs:` path | Fails: not accepted as a file |
| Package imports from unsynced Text DATs | Fail (`ModuleNotFoundError`); only flat DAT names import |
| Zip survives `save` and `loadTox` | Yes; import works from the loaded copy |
| Size | `core` + `drivers` zip to 103 KB; tox with it 100 KB |
| XL3 answers the identity request `F0 7E 7F 06 01 F7` | Yes, one frame later on MIDI In; the driver ignores it |

- Put the finder first in `sys.meta_path`: behind `PathFinder` it leaves `None` entries in `sys.path_importer_cache`.
- Disk references of the COMP on 2026-11-25: 2 `externaltox`, 19 synced DATs (18 `.py`, `panel.html`), `table_map`, `table_profile`, `error.html` read by `access.py`.
- For a tox without files: sync off, HTML and profile embedded, package from the zip; presets stay on disk.
- Identity requests carry no nonce: a host tracks its own requests and treats any other reply as a second host.
- Built 2026-11-26 on this record: [another host](device.md#another-host).
- Not verified: the reply reaching a second client on the same port (hand check with the browser).

## Rejected

| Option | Reason |
|---|---|
| Rust core as WASM and a Python extension | Rewrite; native module in TouchDesigner; breaks module reload |
| Python to JS transpilers (Transcrypt, own) | Tuple equality, `Counter`, `_replace`, `\Z` break or drift silently |
| TypeScript core run inside TouchDesigner | Needs a native JS runtime, or the Web Render TOP in the event path |
| MicroPython in WASM | A Python 3.4 dialect: a second variant of `core` |

## Not covered by any route

- Web MIDI timing and permissions (not tested).
- Adapter behaviour (step rounding, change events, lil-gui private fields): vitest only (`tests/adapters`), no vectors.
- TouchDesigner-only behaviour: `bindExpr`, the undo stack, renames, the 4 Hz poll.
- Several panels on one page: the state modules of `web/src` are singletons.
- An embedded panel inside the Web Render TOP: cursor and Ctrl keys need `page: true`.
