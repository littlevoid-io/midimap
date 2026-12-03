# TouchDesigner host

In TouchDesigner, Midimap is a COMP whose operators only move data: MIDI in, par changes, table edits and a slow poll all end in calls on one `Host` object from the core. A second COMP, `panel`, serves the panel page and shows it in a window. This page explains how those pieces fit, what a save stores, and the workarounds that look odd without their reason.

Use: [touchdesigner.md](../touchdesigner.md). Ports: [architecture.md](architecture.md#host-ports). Page: [panel-page.md](panel-page.md).

## Network

`midimap.tox` stays in `src/midimap`, beside `devices/`; its DATs load `td/<file>` by `parent().fileFolder`.

| Trigger | Leads to |
|---|---|
| Profile, driver or map table changes | `Load`: `Host.load`, then `Host.connect` |
| A MIDI device is plugged or unplugged | `Host.reconnect`, a start 0.5 s after the last change |
| MIDI in | `Host.receive`: target pars, then state to the page |
| A par of the COMP changes | Flush, bind, load, relight, or `Host.act` for page `Actions` |
| A target owner is renamed, moved, removed | Bind |
| The poll, 4 times a second | `Host.poll`: Follow, joins, stale marks |
| End of a frame with changes | `bindings` and `state` to the page |

- `MidimapExt(Binder)` holds the `Host` on the ports of `td/comp/`; callbacks only call extension methods.
- The device starts one frame after `Load`, once the ports are open.
- A delayed `run` does not fire while the timeline is paused: starts and retries wait for play.
- The poll runs only while Follow needs it or `Pollalways` is on: about 0.1 ms per run.
- A moved `.py` file needs its `file` par set again in TouchDesigner and the tox saved.

## Pars

- Custom pars are declared in code (`td/comp/pars.py` and its siblings, help texts in `help.py`), not in the tox.
- `MidimapExt.Build` adds missing pars; it destroys none, so a removed par stays until destroyed by hand.
- Some defaults are expressions that follow the device in use, through a `tdu.Dependency` (`td/comp/driver.py`).
- A member an expression reads must be a dependable property; a plain attribute can go stale.
- Page `Controls` holds one par per control, bound by `bindExpr` to its target on the current page.

## What a save stores

A tox save writes every par and child of the COMP, including what the device, the page and each bind wrote: status, ports, the map tables, `Controls` bindings, target paths, window place, `Panelkey`.

- So the library toxes are saved only from a default state ([saving the toxes](../agents/saving-toxes.md)).
- `COMP.dirty` follows edits in an undo context, not code writes: a map edit does not mark the tox dirty.
- `savebackup` is on: the toe also holds a copy of the midimap network.

## Project save

```mermaid
sequenceDiagram
  participant T as TouchDesigner
  participant X as Save hook
  participant H as Host
  participant F as Preset files
  T->>X: pre save
  X->>H: Save
  H->>F: write map and values
  T->>T: write toe
```

- `execute_save` calls `MidimapExt.Save()` before a project save: the current preset's files, or `_live.*`.
- Writes go to `<file>.tmp`, then `os.replace`; an `OSError` is logged and shown, never raised into the save.
- Only a project save triggers it (File > Save, Ctrl+S, `project.save()`); a tox save does not.

## Panel server

- `panel` (`td/panel/`) serves the built page from a Web Server DAT; its WebSocket carries the protocol.
- A request without the right key is refused; the error page runs no script and echoes nothing.
- Opening the panel without a built page starts the build and shows a loading page.
- Port: a Web Server DAT on a taken port shows no error and takes the port.
- So `PanelExt.Claim` checks `Panelport` first and moves it to the next free one.
- TLS: `Panelsecure` sets `PanelExt.Secure` once `web/certificate` holds key and certificate ([certificate.py](../../src/midimap/td/panel/certificate.py)).
- Missing, `npm run certificate` makes them in a worker thread ([certificate.ts](../../web/build/certificate.ts)); a current one is kept.
- `Secure` drives `secure` of `webserver`, the scheme of `Panelurl` and of `webrender`, by expression.
- The browser of `webrender` rejects the self-signed certificate: it runs with `--ignore-certificate-errors` while `Secure` is set.
- Window: its place is written back to the `Panel*` pars when a resize settles and before a project save.

## Quit

A Web Server DAT that stops blocks the main thread 10 s for each open connection that is not a WebSocket.

- Every response carries `Connection: close`, so no connection is kept after a request.
- The browser of `webrender` opens an idle connection at each page load.
- So `PanelExt.Exit` turns `webrender` off at quit: 2.4 s instead of 13 s, measured 3 s after a page load.
- Still open: a browser on another machine, or another Web Server DAT of the project (an MCP server).

## Size

- The page renders at the pixel size of its window; `View` (`td/panel/view.py`) throttles size changes to one per 100 ms.
- While the size changes, `panel` shows a held frame, blurred and stretched.
- The live view returns once the page reported the last size and `webrender` holds a frame.
- Stall: CEF can stay without a frame after a drag of the window edge; only a repaint of the page ends it.
- So the page repaints after every resize, and the host asks again every 100 ms (`td/panel/stall.py`).

## Cursor and input

- The page reports its CSS cursor; only the page in `webrender` may set it, proven by a one-time code.
- A Panel COMP has few cursors: no grab, no diagonal resize; the mapping is in `PanelCursor`.
- Mouse events reach the page through `interactMouse` (`td/panel/mouse.py`).
- A held left button also sends `pointer` messages, so a drag goes on outside the panel.
- Modifier keys are read with each mouse move; a drop carries none.

## Export

The release artifact is `midimap.tox` as one file without external files: network, Python and page inside. Code: `td/export/`.

- Pulse `Exporttox` on page `Dev`, or run `npm run export` without an open project ([release](release.md)).
- The source COMP is only read; a copy is built beside it as `midimap_export`, saved and destroyed.
- The copy loads `panel` from the saved `panel.tox`: save that first when its operators changed.
- The copy is inert: built with pars at neutral values before any operator exists, tables emptied.
- So it never opens a MIDI port or a server, and no key lands in the file.
- The shipped defaults (`Active` on, `Driver` `auto`, panel on) are then patched into the saved file with `toeexpand`.
- Python travels as a zip in the VFS, imported as `_midimap` through `midimap_importer`.
- The zip follows the wheel's file rule; `tests/test_export.py` compares both.
- Files that are no modules (pages, device tables) are unpacked once to `%TEMP%/midimap/<digest>`.
- A project `driver.py` still runs from its file ([device folders](../device.md#device-folders)).
- Limit: one version of `midimap.tox` per TouchDesigner session, since the modules are shared.
