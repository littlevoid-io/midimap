Status: built, not checked live

# Web link

A WebSocket link between a page and a TouchDesigner Web Server DAT: handshake, reconnect, roles, the page cursor and size.

- One socket per page, on the host's own Web Server DAT; no server or port of its own.
- Link messages carry the type prefix `link.`; every other message passes to the host untouched.
- The page of the host's Web Render TOP claims the role `panel`; only it sets the cursor and reports its size.
- No authentication of its own: the host's `accept` check runs at open.
- No tox: the host passes its Web Server DAT, Web Render TOP and Panel COMP.
- Part of the mapper: host module in `weblink/`, page module in `web/src/weblink/`.
- User: the mapper panel (`panel/panel.py`, `web/src/socket.ts`).

```mermaid
flowchart TD
  A[Page connects] --> B[Hello]
  B --> C[Host welcomes]
  C --> D[Claim code]
  D --> E[Page claims]
  E --> F[Cursor changes]
  F --> G[Panel cursor]
```

## Protocol

| Message | Direction | Shape |
|---|---|---|
| `link.hello` | page to host, each connect | `{"type": "link.hello", "version": 1}` |
| `link.welcome` | host to page | `{"type": "link.welcome", "version": 1}` |
| claim call | host to its Web Render TOP | `executeJavaScript("globalThis.weblink?.claim('<code>')")` |
| `link.claim` | page to host | `{"type": "link.claim", "code": "<code>"}` |
| `link.cursor` | page to host, on change | `{"type": "link.cursor", "name": "grab"}` |
| `link.size` | page to host, after a resize and each claim | `{"type": "link.size", "width": 1100, "height": 600, "ratio": 1.5}` |
| `link.repaint` | host to its Web Render TOP's page | `{"type": "link.repaint"}` |

- Another version, a message before the hello, or a socket the link did not accept: the socket is closed.
- Host messages flow after the welcome; the host sends its state from `joined`.
- Disconnect and pointer leave need no message: the host sees both.

## Claims

- Rule: the host makes a claim call after every welcome, for any page.
- Also on the pointer entering the Panel COMP while no page holds the role.
- Code: `secrets.token_urlsafe(16)`, not tied to a socket, single use, valid 10 s (`LIFETIME`).
- An unknown, used or expired code claims nothing; codes are never logged.
- The last claim wins; a claim of the page that holds the role changes nothing.
- The page sets `globalThis.weblink` before its socket opens; a page without the link ignores the call (`?.`).
- A claim while the page's socket is closed is dropped; its next hello brings a new call.
- Each claim makes the page report its cursor and size again.

## Size

- `link.size`: the CSS size (`innerWidth`, `innerHeight`) and `devicePixelRatio` the page painted at.
- Sent two animation frames after the last `resize` (the second runs after a frame at that size was painted).
- Panel role only; the host gets device pixels: `round(width * ratio)`, `round(height * ratio)` (`painted`).
- Why in the link: any Web Render TOP host sets a resolution and needs to know when the page painted at it.
- The mapper uses it to show its live page again and to detect a stalled browser ([panel](../docs/panel.md#size)).

## Repaint

- `repaint.ts`: one full repaint without a visible change: body `opacity` 0.999 for two animation frames, then back.
- Why: the browser of a Web Render TOP (TouchDesigner 2025.33230) can stall after a resize with an empty texture.
- Damage to the page ends that stall; this change was measured to end it at once.
- The page repaints after every `resize`, before its `link.size`.
- The host asks for more with `repaint()` (`link.repaint`, panel role only), e.g. while its texture has no frame.
- A request while one runs adds nothing: its restore is a change too.

| Case | What happens | Covered by |
|---|---|---|
| First load | Hello, welcome, call, claim | Welcome rule |
| Reload of the Web Render TOP (`reloadsrc`) | Old socket closes: role released, arrow; new page says hello | Close, welcome rule |
| `url` change of the Web Render TOP | As a reload; a page without the link ignores the call | Close, `?.` |
| Navigation away and back | Away: close, role released; back: hello | Close, welcome rule |
| Socket drop, page still loaded | `partysocket` reconnects; new socket says hello; the call reaches the same page | Welcome rule |
| Web Server DAT off and on | `onServerStop` forgets every socket; pages reconnect and say hello | `stopped`, welcome rule |
| Extension made again | The new link closes any socket it does not know at its next message; the page reconnects | Unknown socket rule |
| A phone or browser tab on the same server | Its hello makes a call; the Web Render TOP's page claims again; the phone never sees a code | Welcome rule |
| Two Web Render TOPs on one server | Only the host's `render` gets calls; the other page never claims | `render` |
| Panel's socket closes | Role cleared, arrow | Close |
| Call made while the Web Render TOP does not cook | Unknown whether it is queued or dropped (live test 3) | Next hello, or the pointer entering the panel |

## Page module (`weblink.ts`, `cursor.ts`, `size.ts`, `repaint.ts`)

- `new PageLink({ url, receive, ready, closed })`: `send(message)`, `close()`; `receive` gets host messages only.
- Socket: `ReconnectingWebSocket` of `partysocket/ws`; 1 s, growing 1.5 times per try, at most 10 s.
- `maxEnqueuedMessages: 0`: nothing is sent while closed, so nothing stale after a reconnect.
- The cursor and size watches start with the first claim: other pages never send `link.cursor` or `link.size`.
- Pointer events on `window` (capture, passive) record the point; one check runs after them (`setTimeout`).
- Check: computed `cursor` of `elementFromPoint`; a list counts by its last keyword.
- `auto` is `text` over an editable element, else `default`.
- Forced drag cursors (`.dragging * { cursor: grabbing !important }`) come through the computed style.
- The panel page imports it by relative path (`./weblink/weblink`).
- Tests: `web/tests/weblink/`; lint and tests run with the page (`npm run lint`, `npm run test`).
- Pages without a build: not supported; a bundle would vendor `partysocket` (needs owner approval).

## Host module (`link.py`, `codes.py`, `cursor.py`, `paint.py`)

- `WebLink(server, accept, receive, joined, render=None, panel=None, clock, sized=None)`; operators as callables.
- `sized(size)`: the page holding the role painted at `size` (device pixels).
- `repaint()`: asks the page holding the role for one repaint (`link.repaint`).
- Web Server DAT callbacks: `onWebSocketOpen` -> `open`, `onWebSocketReceiveText` -> `receive`, `onWebSocketClose` -> `close`, `onServerStop` -> `stopped`.
- `send(message)`: every welcomed page. `sendPanel(message)`: the page holding the role.
- `closeAll()`: e.g. after the host's key changed. `inside(over)`: from the Panel Execute value `inside`.
- `PanelCursor` writes `panel.par.cursor` only on a change; the arrow outside the panel.
- The link logs nothing; it never reads or sends the socket address or a key.
- Tests: `tests/test_weblink_claims.py`, `test_weblink_link.py` (fake server, render and panel) in the mapper folder.

## Cursor mapping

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

- Panel COMP par `cursor` (Derivative `Container_COMP`, `Button_COMP`): the docs list seven names; the menu of 2025.33230 also has arrow cursors (`arrowUpDown`, `arrowLeftRight`, `arrowAll`, diagonals). No grab.
- `executeJavaScript(script)` runs one line, returns None (`WebrenderTOP_Class`); `inside` (`Panel_Value`).

## Rejected

- Page title and Info DAT: refresh unclear; changes the title; one host only.
- `executeJavaScript` polling: returns nothing; per-frame Python.
- A server per link: a port per page; a second socket beside the host's.
- Own reconnect code: a fixed delay; the library has backoff.

## Live tests (TouchDesigner 2025)

1. `op('<panel>').par.cursor.menuNames`: the seven names above.
2. Hover a button, the reorder page map, a text field: hand, hand, I-beam; empty space: cross.
3. Panel not shown (`webrender` not cooking): pulse `reloadsrc`; then show the panel. `Link.panel` set before the pointer enters: the call ran; set only after entering: it was dropped and the enter recovered.
4. Mouse at rest over the panel while a drag starts (press on a page map): hand without a move.
5. Pulse `reloadsrc`: one claim call, `Link.panel` set again; `Link.panel` is None between.
6. Phone connected: `pointer` and `keys` reach the panel only (phone devtools show none).
7. `Panelactive` off and on: the page reconnects within 10 s; the cursor follows again.
8. Reinitialize the extension: the first message of the page closes its socket; it reconnects.
9. After a hover, save `panel.tox` with the mouse elsewhere: `cursor` saved as `pointer`; `COMP.dirty` stays clear.
