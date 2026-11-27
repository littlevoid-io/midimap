# Package

The npm package `@littlevoid/midimap`, built from `web/`: the browser host, the panel, the adapters and a Vite plugin.

Status: built 2026-11-25, version 0.1.0, not published. Usage for app developers: [web/README.md](../web/README.md). Host: [browser.md](browser.md).

## Entries

| Export | Source | Content |
|---|---|---|
| `.` | `src/index.ts` | `createMidimap`, `FLAGS`, `mountPanel`, `ObjectAdapter`, `startDrag`, `endDrag`, `dragged`, types (`Adapter`, `Action`, `Param`, ...) |
| `./dialkit` | `src/adapters/dialkit.ts` | `dialkitAdapter(panel, { unsaved })`: controls, the version menu, and the actions save, save as, reset, previous, next ([browser](browser.md#little-dialkit-panel-controls)); types `DialKitOptions`, `Unsaved` |
| `./lil-gui` | `src/adapters/lilgui.ts` | `lilGuiAdapter` |
| `./tweakpane` | `src/adapters/tweakpane.ts` | `tweakpaneAdapter(pane, name?)` ([browser](browser.md#tweakpane)) |
| `./testing` | `src/dev/xl3.ts` | `FakeXl3`, `PORTS`: no device, for tests and demos |
| `./vite` | `build/vite.ts` | Vite plugin `midimap()` (Node) |

- `dragged()`: what the drag in progress carries (`Dragged`: `targets`, `owners`), null without one; public.
- For an own drop zone: `zone.ondrop = (event) => { const items = dragged(); if (items) midimap.drop(items, u, v) }`.
- Entry list and externals: `build/entries.ts`.
- One `.d.ts` per entry, shared types in `dist/adapter.d.ts`.
- `sideEffects: false`; no install scripts (`prepare` removed: `npm run types` generates `src/protocol.ts`).

## Build

| Command | Output |
|---|---|
| `npm run library` | `src/protocol.ts`, then both steps below, into `web/dist/` (not in git) |
| `vite build --config vite.library.ts` | Browser entries as ES modules; shared chunks `plate.js` (drag state, outline geometry of the panel), `tracker.js` (adapter code) |
| `rolldown -c rolldown.config.ts` | `runtime/worker.js`, `runtime/midimap.zip`, `vite.js`, every `.d.ts` |
| `npm run library:watch` | `library` once, then both steps again on each change (`scripts/watch.ts`); the zip also on a change of its Python files |
| `npm pack` | Runs `library` (`prepack`), writes `littlevoid-midimap-0.1.0.tgz` |

- Declarations: `rolldown-plugin-dts` with `vue-tsc` (`tsc.vue`).
- `midimap.zip`: `archive()` of `build/sources.ts`; paths start at `midimap/`; sorted entries, one fixed time.
- `midimap.zip` bytes are the same on every platform: the checkout is LF (`.gitattributes`).
- `version`: equal to `VERSION` of `src/midimap/version.py`; `python tools/version.py` fails otherwise (CI job `python`).
- CI: job `package` of `midimap.yml` packs and uploads the tarball as artifact `midimap-package`; not run in this repo yet.

## Bundled and external

| Part | In the package | Why |
|---|---|---|
| Vue, Reka UI, VueUse | Bundled into `index.js` | The panel is its own app in a shadow root; the app needs no Vue |
| Panel CSS, Tailwind | Bundled as strings, adopted by the shadow root | The app needs no Tailwind or CSS import |
| Fonts (IBM Plex, Material Symbols cut) | Data URLs in `index.js` | No font files to serve, no network |
| Adapter drag styles | Strings in `tracker.js`: overlay and tab in a shadow root with the panel tokens, mark sheet adopted by the document | No CSS import; selectors only `[data-midimap-drag]` |
| `zustand` | Dependency, external | `Midimap.store` and `storage` use its types |
| `pyodide` | Dependency, never bundled | The plugin serves its files; one version for module and runtime |
| `lil-gui`, `tweakpane`, `dialkit`, `@littlevoid/little-dialkit` | Optional peers, external | Adapters use the app's classes (`instanceof`) |
| `@tweakpane/core` | Dev dependency, external; types only | Tweakpane's declarations import it; a TypeScript app installs it too |
| `vite` | Optional peer `^8` | `./vite` only |
| `partysocket` | Not in the package | `panel.html` only (socket transport) |

- `process.env.NODE_ENV` is set to `production` in the build: no `process` needed at run time.
- `license`: MIT (`LICENSE` in the repo root).

## Run time

- `createMidimap` starts `new Worker(new URL('worker.js', base), { type: 'module' })`.
- `base` defaults to `midimap/` of the document; the app's bundler never sees the worker.
- `worker.js` imports `./pyodide/pyodide.mjs`; Pyodide then loads its files from `pyodide/`.
- `midimap()` serves `midimap/` below Vite's `base` in dev and emits it on build.
- Files: `worker.js`, `midimap.zip` from `dist/runtime/`; `pyodide/*` from the installed `pyodide`.
- Repo dev server (`build/repo.ts`): `worker.js` imports `src/host/worker/worker.ts`; `midimap.zip` packed per request.
- `mountPanel` calls `Transport.mount(element)`: `WorkerTransport` makes `element` a drop zone (`src/host/zone.ts`).

## Publishing

- Blocked: `"private": true`; `npm publish` refuses. `npm pack` works.
- To publish: remove `private`, add `"publishConfig": { "access": "public" }`, log in to the `@littlevoid` scope.
- Then: `npm publish` from `web/` (runs `prepack`).
- Not decided: a publish job in CI (needs an npm token).

## Consumer check

Record of 2026-11-25: a plain Vite 8 app outside the repo (no Vue, no Tailwind), the tarball, lil-gui, `FakeXl3`; Chrome.

| Check | Dev server | Production build, `vite preview` |
|---|---|---|
| `midimap.ready` (worker ms total) | 1274 | 1300 |
| `midimap.bind`, knob move, LED and display SysEx | Pass | Pass |
| Alt-drag of a lil-gui row onto the panel (synthetic drag events) | Pass | Pass |
| Reload restores the map | Pass | Pass |
| Requests to another origin | None | None |

- Sizes: tarball 331 KB; installed package 691 KB, `pyodide` 13.9 MB; app `dist` 14.1 MB (JS 465 KB).
- `tsc` 7 type checks the app against the declarations (`skipLibCheck` off).
- Not verified: React or Vue apps, Vite 7, a non-root `base`, Firefox, a real XL3.
