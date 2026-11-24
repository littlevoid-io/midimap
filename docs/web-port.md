# Web port: options

Status: designed, not built. Plan: [PLAN.md](../PLAN.md#web). Digest of three independent reports (2026-11-24).

## Summary

- Goal: the mapper logic in a browser, with Web MIDI and DialKit / lil-gui targets, without drift from TouchDesigner.
- All three agree: Python is the reference; a rewrite in a third language (Rust, Haxe, F#) is rejected.
- All three agree: the host logic in `comp/` must move into `core` first, on every route.
- Split: run the Python files in the browser (Pyodide) or port them to TypeScript by hand.
- Recommended: shared steps 1 and 2 below, then a one-day Pyodide spike decides the route.
- Drift exists today: `valueText` (`.3g`) and JS `toPrecision(3)` differ on ties and trailing zeros.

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
| Runtime cost | 10 to 17 MB, cold start 1 to 5 s (old figures, not measured) | None |
| Debugging | Python tracebacks only | Browser devtools |
| For a web developer | A Python runtime in the bundle; no single file | A plain npm package |
| Each later change | Once | Twice |

## Shared steps (either route)

1. Move plan, page, edit, group, pin and preset logic from `comp/` into `core`, behind ports: `Store` (rows), `Targets` (find, read, write, describe), `Files` (preset texts), `History` (undo).
2. Move `ACTIONS`, styles and the curve name table (with the little-dialkit names) into `spec/` as data.
3. Conformance suite: vectors split by kind, event traces recorded from Python (`spec/record.py`), a check that fails on stale traces, stale `protocol.ts` or a stale `panel.html`.
4. One `panel.html` for both hosts: WebSocket in TouchDesigner, `postMessage` for the local host (iframe or popup).
5. Adapter per panel library: `params()`, `read(target)`, `write(target, value)`, `watch(changed)`; target `<panelId>:<path>`.
6. Map and presets as the same tsv texts, kept in localStorage; the app decides where files go.

## Spike (one day, after step 1 or on `core` as it is)

| Measure | Pass |
|---|---|
| Cold start offline from committed files | under 5 s |
| p99 per `receive` call at 1 kHz for 60 s | under 1 ms |
| Loading without a server (`file://`, inlined) | works, or a local server is acceptable |
| pytest inside Pyodide (Node) | 637 pass |
| Web MIDI with SysEx in the same page | works |

- States and feedback run once per animation frame, as `Flush` does in TouchDesigner.
- Fail: hand port, gated by the suite of step 3.

## Decisions (owner)

| Question | Options | Recommendation |
|---|---|---|
| Route | Pyodide; hand port | Spike first; Pyodide if it passes |
| Pyodide files in git | Commit (10+ MB per upgrade); build on install | Owner to say: counts as a vendored runtime |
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

- Web MIDI timing, permissions and Windows port sharing with TouchDesigner (not tested).
- Adapter behaviour: step rounding, change events on a programmatic set, lil-gui ranges from private fields.
- TouchDesigner-only behaviour: `bindExpr`, the undo stack, renames, the 4 Hz poll.
