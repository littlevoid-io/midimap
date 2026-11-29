# Panel in TouchDesigner

The `panel` COMP: server, key, port, window, size, cursor and input. Page: [panel.md](panel.md). Other machines: [panel.md](panel.md#other-machines). Link: [weblink](weblink.md).

## Server

- A Web Server DAT serves the page on 127.0.0.1; sockets run the web link, then the [protocol](protocol.md).
- Page and socket need the key: `Panelkey`, saved with the project, made at the first start.
- `Panelkeyrequired` off: every machine that reaches the port drives the panel.
- A change of `Panelkey` or `Panelkeyrequired` closes every socket; a page with the key connects again.
- Key check: `hmac.compare_digest`. No or wrong key: 403. Path other than `/`: 404.
- Method other than GET: 405. Built page missing: 500. Error page: no scripts, no echo, `no-store`.
- A page reconnects with backoff: 1 s, growing 1.5 times per try, up to 10 s.
- `Panelactive` off stops the server and the Web Render TOP browser.
- Opening the panel without a built page starts the build and serves a loading page; a failed build shows there.

## Quit

Measured in TouchDesigner 2025.33230: a Web Server DAT that stops (quit, `active` off) blocks the main thread.

| Open connection | Wait at quit |
|---|---|
| WebSocket | None |
| Kept open after an HTTP request | 10 s, once per server, while the server keeps it (under 38 s) |
| Without a request (the server keeps it 60 s) | 10 s for each |

- Every response carries `Connection: close` (`PanelExt.Serve`): no connection is kept after a request.
- The browser of `webrender` opens a connection without a request at each page load.
- `execute_save` (`exit` on) calls `PanelExt.Exit` at quit: `webrender` goes off, its browser closes its connections.
- Quit 3 s after a page load: 13 s before, 2.4 s with `PanelExt.Exit`.
- A browser on another machine can hold such a connection: up to 10 s each at quit.
- Other Web Server DATs of the project wait the same way, for example an MCP server after a request.

## Port

- `Panelport` (default 9981) is checked before the server starts: `PanelExt.Claim` (`td/panel/port.py`).
- A port another program serves: `Panelport` moves up to the first free one of 20.
- Reason: a Web Server DAT on a served port shows no error and takes the port.
- `Claim` runs at the start, when the panel opens and when `Panelactive` changes; not when `Panelport` is typed.

## Window

- `Panelopen` opens `window_panel` at `Panelx`, `Panely`, `Panelwidth`, `Panelheight` (panel units, least 200).
- An open window comes to the front where it is.
- Its place goes back to those pars when a resize settles, when the pointer enters or leaves, before a project save.
- A move followed by a close without the pointer entering again is not stored.
- A place on a display that is gone: `window_panel` shifts onto a display.
- A viewer opened another way opens at the last `w`, `h`; its place is not stored.

## Size

- Page size in TouchDesigner: 16 to 8192 px per side; a held frame shows while it changes (below).
- The page renders at the pixel size of its element or window: sharp, not stretched.
- The page lays out from its element sizes (`useElementSize`): a resize needs no reload.
- `sizefromwindow` of `panel` is on: its window sets `w`, `h`; `webrender` renders at that size.
- `dpiscale` of `webrender` keeps its default: a CSS pixel of the page is one panel unit.
- `View` (`td/panel/view.py`) takes a new size from `panelexec_panel` (`screenw`, `screenh`).
- Pace (`Resize`): the first change at once, then at most one every `THROTTLE` (100 ms), then the last.
- `panel` shows `null_view`: `switch_view` picks the live `webrender` or the held frame.
- Held frame: `cache_hold`, blurred, stretched to the panel; taken from the live frame at a new size.
- Release: the page reported the last size (`link.size`) and `webrender` holds a frame (alpha above 0).
- While a release is pending a check runs once per frame; none otherwise.
- Live: only `webrender` cooks.

## Stall workaround

- TouchDesigner 2025.33230 (CEF) can stall after a drag of the window edge: `webrender` stays without a frame.
- A repaint of the page ends it; cooking or resizing `webrender` does not.
- The page repaints itself after every `resize`, before its `link.size`.
- Host (`Release`, `td/panel/stall.py`): no release 100 ms (`WAIT`) after the size: `link.repaint`, then every 100 ms.
- 3 s (`LIMIT`) without a release: one warning; checks end, the held frame stays.

## Cursor

- The page in `webrender` reports its CSS cursor (`link.cursor`); `PanelCursor` sets `cursor` of `panel`.
- Only that page sets it: it claims the role `panel` with a one-time code.
- Outside the panel and after the page's socket closes: the arrow.

| CSS cursor | TouchDesigner `cursor` |
|---|---|
| `default`, `auto` (not editable) | `pointer` (Normal Select) |
| `pointer`, `grab`, `grabbing` | `linkselect` (Link Select) |
| `text`, `vertical-text`, `auto` (editable) | `ibeam` (Text Select) |
| `crosshair`, `cell` | `cross` (Precision Select) |
| `wait`, `progress` | `busy` (Busy) |
| `none` | `invisible` (Invisible) |
| `move`, `all-scroll` | `arrowAll` |
| `ns-resize`, `row-resize` | `arrowUpDown` |
| `ew-resize`, `col-resize` | `arrowLeftRight` |
| Any other (diagonal resize, `not-allowed`) | `pointer` |

- The `cursor` menu of a Panel COMP (2025.33230) has seven documented names plus arrow cursors; no grab.

## Input

- `panelexec_panel` -> `PanelExt.Mouse` (`td/panel/mouse.py`): moves, left press and release, wheel.
- `edit`: moves go to `interactMouse` at `insideu`, `insidev`; left held, also as `pointer` messages.
- `perform`, left held: moves go as `pointer` only; the release goes to the press point.
- `pointer` carries `u`, `v`, beyond 0..1 outside the panel: drags go on outside.
- A right press: `interactMouse(rightClick=1)`; the page opens the menu on `contextmenu`.
- Wheel: `interactMouse(wheel=)` at the last mouse point; up is more.
- Double click: the page counts two `pointerdown`s.
- `ctrl`, `shift` are read with each move: a key change shows with the next move (`keys` message).
- `keyboardin` passes keys while the panel has focus; a key with Ctrl reaches the page as its own `keydown` (`td/panel/keys.py`).
- A drop carries no modifier keys. Drag position: `dragrollu`, `dragrollv`.
- `Mouse Wheel` of `panel` off: no wheel on the panel.
