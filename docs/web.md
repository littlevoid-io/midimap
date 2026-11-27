# Web page

Stack, mount and code of the panel page in `web/`, and its dev pages. Commands: [development](development.md#key-commands).

## Stack

- Vite, TypeScript, Vue 3, Reka UI, Tailwind 4.
- `td/panel/panel.html` is the build: one file, scripts inlined, committed; styles travel as strings in the script.
- Components compile in custom element mode only to get their styles as strings (`vite.config.ts`).
- Tailwind scans the panel sources only: `src/` without `dev`, `host`, `adapters` (`@source` in `styles.css`).
- A project needs no Node.
- The Web Render TOP of TouchDesigner 2025.33230 is Chromium 132.
- TypeScript is pinned to 6: `vue-tsc` 3.3 and `typescript-eslint` 8 do not support 7.
- Generated, not in git: `src/protocol.ts` (`npm run types`), `web/generated/`. Built, committed: `td/panel/panel.html`.

## Mount

- `mountPanel(element, transport, options?)` (`src/panel.ts`) renders the panel into `element`; returns `unmount`.
- `Transport` (`src/transport.ts`): `connect(events)`, `send`, `disconnect`; events `receive`, `closed`.
- The panel talks to its host only through the transport; `src/state/host.ts` sends through it.
- Messages are plain JSON (`spec/protocol.json`): they survive `structuredClone`, so a worker can carry them.
- `src/socket.ts`: the TouchDesigner transport, the web link to the address of the page.
- `midimap.transport`: the browser host transport, to the worker ([browser.md](browser.md)).
- `Transport.mount(element)` (optional): called on mount; the browser host makes `element` a drop zone.
- Embedded (default): renders in a shadow root of `element`; host page styles do not reach it.
- Styles: constructed sheets adopted by the shadow root (`src/sheets.ts`); nothing goes into `<head>`.
- Fonts and registered CSS properties are copied to the document: they act only there.
- `.panel` resets inherited properties (`all: initial`); the panel's custom properties sit on it.
- Embedded keys: only those typed while the focus is inside the panel.
- `page: true`: no shadow root, styles in the document, keys of the window; `panel.html` uses it.
- Reason: TouchDesigner finds the cursor and sends Ctrl keys through the document.
- One panel per page (`src/state/frame.ts`): a second mount throws.

## Structure

- The page owns the geometry: `zones.ts` finds the control at a point (`data-control`).
- Reka UI gives the color and curve popovers (`ColorMenu`, `CurveMenu`) and a control's menu (`ActionMenu`, `ContextMenu`; `menuOf` in `menu.ts`).
- Tooltips: Reka UI, one `PanelTooltip` around any trigger; no native `title` on the page.
- `TooltipProvider` in `App.vue`: `DELAY_MS`, `SKIP_MS`, `disable-hoverable-content` (the panel pointer can jump).
- Tooltip content takes no pointer events: `zoneAt` and drops see through it.
- Every icon button, mode item, page map, preset name, group and binding name has one (`PanelTooltip`).
- A tooltip opens after 400 ms of hover; a neighbour within 300 ms opens at once.
- It closes on leave, press and click; none during a drag, the lasso or a drop.
- Focus opens one from the keyboard only; touch opens none.
- VueUse measures the grid and the tab.
- Curves: `src/easing.ts` ports `core/easing`, checked against `spec/vectors/curves.json`; names from `spec/curves.json`.
- Mode: `src/state/mode.ts` reads `state.mode` and sends `switch`.
- Gestures: `src/components/perform`, `src/gestures.ts`, `src/state/drive.ts` ([perform](perform.md#gestures)).
- Presets: `src/state/presets.ts` (names, actions), enabled rules in `src/presets.ts`.

## Code

Modules of `web/src`; the browser host: [code.md](code.md#browser-host).

- `state/`: `host` (sends through the transport), `frame`, `panel`, `lasso`, `preview`, `drag`, `pages`, `reorder`, `messages`, `geometry`, `names`, `keys`, `pointer`, `drive`, `layers`.
- Tab bar actions per selection and layer: `tools.ts` (`toolsOf`; vitest), `state/tools.ts`.
- Layers: `layers.ts` (layer shown, layers to show, fall-through cells; vitest), `LayerToggle` (Reka `ToggleGroup` in the header).
- Page reorder: `reorder.ts` (landing place, bar side; vitest), `state/reorder.ts` (press, drag, release).
- Indicators: `pickup.ts` (pickup, virtual knob), `touch.ts`, `state/positions`, `state/touch`.
- Geometry: `zones.ts`, `tracks.ts`, `geometry.ts`, `plate.ts`, `islands.ts`, `outline.ts`; edits of a drag: `edits.ts`.
- Lights: `lights.ts`, `arcs.ts`, `tones.ts`, `flare.ts`, `lights.css`, `cells.ts`, `overview.ts`.
- Curves: `easing.ts`, `curves.ts`. Tests: `web/tests/`.
- Curve indicator: `CurveIndicator` in `CellCurve` or on the control tab (`ControlTab`, `ControlOutline`, `ControlPart`); threshold `curveInCell`.
- `components/`: `PanelHeader`, `PageOverview` (page maps: `PageDots`), `PanelGrid`, `ControlCell` and faces, `TabBar` and parts, `PanelFooter`.
- `ModeToggle`: Reka `Switch` with a lock thumb: `edit` or `perform`.
- `PanelTooltip`: the one tooltip of the page; `IconButton` wraps a button in it.
- Symbols of the page: `SYMBOLS` in `glyphs.ts`; printed icons: `ICONS` in `icons.ts`.

## Dev pages

- `npm run dev` serves on port 5183; pages linked from `/`.
- The dev server passes the socket on to `ws://127.0.0.1:9981` (fixed; another `Panelport` is not followed).
- `/panel.html?key=<Panelkey>`: the panel page against a running TouchDesigner.
- `/embed.html`: the panel embedded in a host page with hostile styles, unmount and a second mount.
- `/demo.html`: the browser host, a fake XL3, plain-object, little-dialkit, lil-gui and Tweakpane targets.
- Demo: `?midi=web` for Web MIDI; store key `midimap-demo`; tabs share one fake XL3 (`BroadcastChannel`).
- `/fixture.html`: the page with a fake host (below), no TouchDesigner.

## Fixture host

- `src/dev/fixture.ts` is a `Transport`: `bindings` and `state` on connect and after each page message.
- It applies page messages and logs each with `console.debug`; messages pass `structuredClone` both ways.
- `k2` and `s1` wait for pickup, `s2` is picked up: the pickup indicator shows.
- `?pages=<n>`: pages with rows (default 2); move and remove act on them (`src/dev/pages.ts`).
- Curves: `k1`, `k8`, `k11`, `s1` not linear; a curve pick applies (`src/dev/curves.ts`).
- Groups: `noise` (`k1`..`k4`), `grain` (`k7`, `k8`, `k15`, `k16`), `trail` in three islands.
- Device input: `device('<control>', <position>)` in the console; a button 1 pressed, 0 released (`src/dev/device.ts`).
- Presets in memory; names (`src/dev/names.ts`) follow the host's [names](presets.md#names). The build leaves it out.

## Look

- Design tokens (colors, fonts, radii, text sizes): `@theme` of `src/styles.css`.
- Glow and value hover: `src/lights.css` (`--flare`, `--touch`, `--hover`, `glow` utilities).
- Binding colors become OKLCH tones in `src/tones.ts`.
- IBM Plex Sans and IBM Plex Mono (values) come from `@fontsource`, inlined.
- The page loads nothing from the network.

## Icons

- Icons are glyphs of Material Symbols Rounded, by code point.
- Printed icons: `ICONS` in `src/icons.ts`. Page icons: `SYMBOLS` in `src/glyphs.ts`.
- To add an icon: add its code point there and rebuild.
- Code points: in the private use area, or Plane 15 for newer symbols (`dashboard_2_edit` U+FFFD7).
- `npm run build` writes `web/generated/symbols.woff2` (not in git): the font cut to those glyphs.
- Size and weight: `--icon-*` variables in `src/styles.css`.
