# Web page

Stack and build of the panel page in `web/`. Commands: [README](../README.md#key-commands).

## Stack

- Vite, TypeScript, Vue 3, Reka UI, Tailwind 4.
- `panel/panel.html` is the build: one file, scripts inlined, committed; styles travel as strings in the script.
- Components compile in custom element mode only to get their styles as strings (`vite.config.ts`).
- Tailwind scans the panel sources only: `src/` without `dev`, `host`, `adapters` (`@source` in `styles.css`).
- A project needs no Node.
- The Web Render TOP of TouchDesigner 2025.33230 is Chromium 132.
- TypeScript is pinned to 6: `vue-tsc` 3.3 and `typescript-eslint` 8 do not support 7.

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
- Library build: the package `@littlevoid/midimap` ([package.md](package.md)).

## Structure

- The page owns the geometry: `zones.ts` finds the control at a point (`data-control`).
- Reka UI gives the color and curve popovers (`ColorMenu`, `CurveMenu`) and a control's menu (`ActionMenu`, `ContextMenu`; `menuOf` in `menu.ts`).
- Tooltips: Reka UI, one `PanelTooltip` around any trigger; no native `title` on the page.
- `TooltipProvider` in `App.vue`: `DELAY_MS`, `SKIP_MS`, `disable-hoverable-content` (the panel pointer can jump).
- Tooltip content takes no pointer events: `zoneAt` and drops see through it.
- VueUse measures the grid and the tab.
- Curves: `src/easing.ts` ports `core/easing`, checked against `spec/vectors/curves.json`; names from `spec/curves.json`.
- Mode: `src/state/mode.ts` reads `state.mode` and sends `switch`.
- Gestures: one component per kind in `src/components/perform`, travel, fine, wheel and double-click constants on top.
- Fader and encoder share `Gesture` (`perform/gesture.ts`): drag, wheel, double click, host `pointer` moves.
- Hit area of each drive: `perform/area.ts` (`Area`); in `edit` the shape grown by `PAD` px.
- Gesture maths: `src/gestures.ts` (vitest). `src/state/drive.ts` only sends `drive`: moves once per frame, presses at once.
- Presets: `src/state/presets.ts` (names, actions), enabled rules in `src/presets.ts`.

## Code

Modules of `web/src`; the browser host (`src/host`): [browser.md](browser.md#code).

- Mount: `panel.ts` (`mountPanel`), `transport.ts`, `socket.ts`, `sheets.ts`, `state/frame.ts` ([mount](#mount)).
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

## Fixture host

- `npm run dev`, then `/fixture.html`: the page with a fake host, no TouchDesigner.
- `/demo.html`: the browser host with a fake XL3 ([demo](browser.md#demo-and-tests)).
- `/embed.html`: the panel embedded in a host page with hostile styles, a text field, unmount and a second mount.
- `src/dev/fixture.ts` is a `Transport`: `bindings` and `state` on connect and after each page message.
- It applies page messages and logs each with `console.debug`; messages pass `structuredClone` both ways.
- `k2` and `s1` wait for pickup, `s2` is picked up: the pickup indicator shows.
- `?pages=<n>`: pages with rows (default 2); move and remove act on them (`src/dev/pages.ts`).
- Curves: `k1`, `k8`, `k11`, `s1` not linear; a curve pick applies (`src/dev/curves.ts`).
- Groups: `noise` (`k1`..`k4`) on the left, `grain` (`k7`, `k8`, `k15`, `k16`) at the right edge, two rows.
- `trail` in three islands: `k6`, `k9`, `b11`.
- Page `n` of the start binds the first `n` encoders in a color of its own: a move shows.
- Device input: `device('<control>', <position>)` in the console; a button 1 pressed, 0 released (`src/dev/device.ts`).
- The fixture keeps presets and the live state in memory. The build takes `panel.html` only: the fixture stays out.
- Fixture preset names (`src/dev/names.ts`) follow the host's [naming](presets.md#naming); tested with the vectors.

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

## Generated files

- `src/protocol.ts`: from `spec/protocol.json` (`npm run types`); not in git.
- `web/generated/`: not in git.
- `panel/panel.html`: built; do not edit.
