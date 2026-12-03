# Panel page

The panel is one Vue app in `web/` that both hosts show. It draws what the host tells it and sends back positions and intents; every edit is planned and applied by the host. TouchDesigner serves it as a single built HTML file and talks to it over a WebSocket; the browser host mounts it into the app and talks to it from the worker.

See also: commands ([development.md](development.md)), the TouchDesigner side ([touchdesigner-host.md](touchdesigner-host.md)), the browser side ([browser-host.md](browser-host.md)).

## How it works

- `mountPanel(element, transport)` ([panel.ts](../../web/src/panel.ts)) renders the panel; a `Transport` ([transport.ts](../../web/src/transport.ts)) carries the messages.
- Two transports: [socket.ts](../../web/src/socket.ts) to TouchDesigner, `midimap.transport` to the worker.
- The page owns the geometry: it knows which control sits at a point.
- The host owns the map: a preview is the host's plan of an edit, shown but not applied.
- Messages are plain JSON, so a worker can carry them.

## Schema and version

- Message shapes: [spec/protocol.json](../../spec/protocol.json); examples: [spec/vectors/messages.json](../../spec/vectors/messages.json).
- [core/protocol.py](../../src/midimap/core/protocol.py) holds the same shapes as typed dicts; a test compares the two.
- The page generates `src/protocol.ts` from the schema (`npm run types`); it is not in git.
- A new message or field: change `spec/protocol.json` and `core/protocol.py`.
- A changed message shape raises `protocolVersion`.
- On each connect the host sends `welcome` with its version, then `bindings` (every page, no values) and `state` (the page shown, with values).
- A page of another version shows only the mismatch and sends nothing.
- `state` and `bindings` go out at most once per host frame, at its end, and only when changed.

## Embedded or full page

- Embedded (browser host): a shadow root of `element`; only fonts and registered CSS properties go into the document.
- Embedded, the panel takes only keys typed while it has the focus.
- `page: true` (TouchDesigner's `panel.html`): no shadow root, keys of the whole window.
- Reason: TouchDesigner finds the cursor and sends Ctrl keys through the document.
- A second mount on one page throws.
- `panel.html` holds a screen wake lock while visible ([wake.ts](../../web/src/wake.ts)); browsers offer it only on https or localhost (`Panelsecure`).

## The build for TouchDesigner

- `npm run build` writes `src/midimap/td/panel/panel.html`: one file, everything inlined, committed.
- So a TouchDesigner project needs no Node. After a build, pulse `reloadsrc` on `panel/webrender`.
- The Web Render TOP of TouchDesigner 2025.33230 is Chromium 132: the page must run there.
- TypeScript is pinned to 6 until `vue-tsc` and `typescript-eslint` support 7.

## Web link

TouchDesigner serves the panel from a Web Server DAT, and any browser may open it. The web link is a thin layer on that socket that tells the host which page is its own Web Render TOP. Host: [td/weblink/](../../src/midimap/td/weblink); page: [web/src/weblink/](../../web/src/weblink).

- Why: only the embedded page may set TouchDesigner's cursor, report its size and get the host's keys and pointer.
- Handshake: the page says `link.hello`, the host answers `link.welcome`; a wrong version closes the socket.
- Claim: the host runs JavaScript in its own Web Render TOP with a single-use code; that page sends it back.
- A phone on the same server never sees a code, so it cannot take the role.
- The claim repeats after every welcome and when the pointer enters the panel without a role holder.
- `link.*` messages are not in the schema; the panel key never appears in them.
- The page reconnects by itself with a growing delay, at most 10 s; nothing is queued while closed.
- Repaint: the page nudges its opacity for two frames after a resize, which ends a stalled Web Render TOP.

## Dev pages

`npm run dev` serves them on port 5183, linked from `/`:

| Page | Use it to |
|---|---|
| `/fixture.html` | Work on the panel with a fake host, without TouchDesigner |
| `/panel.html?key=<Panelkey>` | Run the dev build against a running TouchDesigner |
| `/demo.html` | Try the browser host with a fake XL3 and every adapter; `?midi=web` for a real device |
| `/embed.html` | Check the embedded panel against hostile page styles and remounts |

- The dev server's socket proxy speaks plain `ws`: turn `Panelsecure` off for `/panel.html?key=`.
- The fixture logs every page message with `console.debug`; fake a device move with `device('<control>', <position>)`.
- The doc screenshots are taken from the fixture (`npm run screenshots`).

## Gotchas

- Tooltips are one Reka UI component and take no pointer events: drops must see through them. No native `title`.
- Cell sizes follow the device profile, not the viewport (container queries).
- Curves are ported from `core/easing` to [easing.ts](../../web/src/easing.ts) and checked against shared vectors.
- Icons are Material Symbols by code point ([glyphs.ts](../../web/src/glyphs.ts), [icons.ts](../../web/src/icons.ts)); the font is cut to the listed glyphs, so add the code point and rebuild.
- A claim made while the Web Render TOP does not cook may be dropped; the next pointer enter recovers.
- After touching the web link, check by hand: cursor shapes over the panel, a phone connected, `Panelactive` off and on.
