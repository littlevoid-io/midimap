# Package

The npm package `@littlevoid/midimap`, built from `web/`: the browser host, the panel, the adapters and a Vite plugin.

- Version 0.1.0 (`version` equals `VERSION` of `src/midimap/version.py`); not published yet.
- Usage for app developers: [web/README.md](../web/README.md). Host: [browser.md](browser.md).

## Entries

| Export | Source | Content |
|---|---|---|
| `.` | `src/index.ts` | `createMidimap`, `FLAGS`, `mountPanel`, `ObjectAdapter`, `startDrag`, `endDrag`, `dragged`, types (`Adapter`, `Action`, `Param`, ...) |
| `./dialkit` | `src/adapters/dialkit.ts` | `dialkitAdapter(panel, { unsaved })`, types `DialKitOptions`, `Unsaved` ([adapters](adapters.md#little-dialkit)) |
| `./lil-gui` | `src/adapters/lilgui.ts` | `lilGuiAdapter` |
| `./tweakpane` | `src/adapters/tweakpane.ts` | `tweakpaneAdapter(pane, name?)` ([adapters](adapters.md#tweakpane)) |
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
| `npm run library:watch` | `library` once, then both steps again on each change (`scripts/watch.ts`); the wheel and zip also on a change of its Python files |
| `npm pack` | Runs `library` (`prepack`), writes `littlevoid-midimap-0.1.0.tgz` |

- Declarations: `rolldown-plugin-dts` with `vue-tsc` (`tsc.vue`).
- `midimap.zip`: the entries of a fresh wheel (`uv build`, `build/wheel.ts`, about 1 s) kept by `BROWSER`.
- `BROWSER` (`build/sources.ts`): `.py` and `.tsv` below `core`, `drivers`, `browser`, `devices`; no dist-info.
- Zip: 136 KB of the 420 KB wheel; the wheel adds `panel.html` (464 KB) and the TouchDesigner host.
- `npm run library` and `npm pack` need `uv`; paths start at `midimap/`; sorted entries, one fixed time.
- `midimap.zip` bytes are the same on every platform: the checkout is LF (`.gitattributes`).
- `python tools/version.py` fails when the versions differ. CI job `package` uploads the tarball ([spec](spec.md#ci)).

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
- `midimap({ devices })`: `midimap.zip` repacked once with those device folders (`build/archive.ts`).
- `deviceFolder`: the app's folders added as `devices/<id>/` per request in dev, once in a build (`build/project.ts`).
- Repo dev server (`build/repo.ts`): `worker.js` imports `src/host/worker/worker.ts`; `midimap.zip` packed per request.
- The dev server, vitest and `test:bridge` pack the source tree by `BROWSER`: no `uv build`.
- A vitest case checks that the wheel and the source tree give the same `midimap.zip` bytes.
- `mountPanel` calls `Transport.mount(element)`: `WorkerTransport` makes `element` a drop zone (`src/host/zone.ts`).

## Local development

- npm workspaces (root `package.json`): `web`, `examples/web-vite`; `npm ci` in the root installs both.
- The example resolves `@littlevoid/midimap` to `web/` (a link); run `npm run library` in `web/` first.
- An app outside the repo: in `web/`, `npm link`, then `npm run library:watch`; in the app, `npm link @littlevoid/midimap`.
- Link the package again after each `npm install` in the app.
- Two copies of a peer (`lil-gui`, `tweakpane`, `dialkit`) break `instanceof`: list them in `resolve.dedupe` of the app.

## Publishing

- Steps, workflow and one-time setup: [release.md](release.md).

## Consumer check

- Checked: a plain Vite 8 app (no Vue, no Tailwind), the tarball, lil-gui, `FakeXl3`, Chrome.
- Dev server and `vite preview`: ready in about 1.3 s, binding, LEDs, display, drags, reload; no other origin.
- Sizes: tarball 371 KB; installed 804 KB plus `pyodide` 13.9 MB; app JS 465 KB.
- `tsc` type checks the app against the declarations (`skipLibCheck` off).
- Not verified: React or Vue apps, Vite 7, a non-root `base`, Firefox, a real XL3.
