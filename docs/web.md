# Web page

Stack and build of the panel page in `web/`. Commands: [README](../README.md#key-commands).

## Stack

- Vite, TypeScript, Vue 3, Reka UI, Tailwind 4.
- `panel/panel.html` is the build: one file, scripts and styles inlined, committed.
- A project needs no Node.
- The Web Render TOP of TouchDesigner 2025.33230 is Chromium 132.
- TypeScript is pinned to 6: `vue-tsc` 3.3 and `typescript-eslint` 8 do not support 7.

## Structure

- Only `src/state/host.ts` talks to the host; a browser host replaces it.
- The page owns the geometry: `zones.ts` finds the control at a point (`data-control`).
- Reka UI gives the color and curve popovers (`ColorMenu`, `CurveMenu`).
- Tooltips: Reka UI, one `PanelTooltip` around any trigger; no native `title` on the page.
- `TooltipProvider` in `App.vue`: `DELAY_MS`, `SKIP_MS`, `disable-hoverable-content` (the panel pointer can jump).
- Tooltip content takes no pointer events: `zoneAt` and drops see through it.
- VueUse measures the grid and the tab.
- Curves: `src/easing.ts` ports `utils/easing`, checked against `spec/vectors/curves.json`; names from `spec/curves.json`.
- Mode: `src/state/mode.ts` reads `state.mode` and sends `switch`.
- Gestures: one component per kind in `src/components/perform`, travel, fine, wheel and double-click constants on top.
- Fader and encoder share `Gesture` (`perform/gesture.ts`): drag, wheel, double click, host `pointer` moves.
- Hit area of each drive: `perform/area.ts` (`Area`); in `edit` the shape grown by `PAD` px.
- Gesture maths: `src/gestures.ts` (vitest). `src/state/drive.ts` only sends `drive`: moves once per frame, presses at once.
- Presets: `src/state/presets.ts` (names, actions), enabled rules in `src/presets.ts`.

## Fixture host

- `npm run dev`, then `/fixture.html`: the page with a fake host, no TouchDesigner.
- `src/dev/` welcomes the link's hello, feeds `state` and `bindings`, applies page messages and logs each with `console.debug`.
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
