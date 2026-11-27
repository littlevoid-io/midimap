# Code map: hosts

Modules of the TouchDesigner host and the browser host. Core: [code.md](code.md). Page: [web.md](web.md#code).

- The TouchDesigner host lives in `src/midimap/td/`; paths below are relative to it.
- `midimap.tox` stays in `src/midimap`: the path consumers load; its DATs load `td/<file>`.

## Root of `td/`

- `midimap.py`: `MidimapExt(Binder)`: `Load`, `Changed`, `Reconnect`, `Relight`, `StartPresets`, `Save`, `Export`.
- `Load`: `Host.load`, then `Host.connect`; an invalid table shows in `Status` (`Connection.note`).
- `Changed`: a table of `datexec_tables`; `table_map` holding the rows bound loads nothing.
- `MidimapExt` members: `Host`; its parts as `Map`, `Edits`, `Groups`, `Pages`, `Pins`, `Presets`, `Undo`, `Clipboard`.
- Callbacks of the COMP: `midiin_callbacks.py`, `chopexec_poll.py`, `datexec_tables.py`, `execute_devices.py`, `execute_save.py`, `opexec_targets.py`, `parexec_midimap.py`.
- Callbacks call extension methods only; the toxes reference them by path (`parent().fileFolder + '/td/<file>'`).

## Network of the COMP

```
table_profile, in_profile, in_driver, table_map ── datexec_tables ── Changed ── Load
execute_devices ── Reconnect ── Host.reconnect ── Host.start (0.5 s after the last change)
midiin ── midiin_callbacks ── Receive ── Host.receive ── targets; Host.sendState
parexec_midimap: control and setup pars ── Flush, Bind, Load, Relight ── midiout
parexec_midimap: store and panel fields, Actions ── fields.changed, Host.act
parexec_midimap: Presetfolder ── StartPresets ── Presets.start
execute_save: project pre-save ── Save ── Host.save
opexec_targets: target owners ── Bind
lfo_poll ── chopexec_poll ── Poll ── Host.poll ── Mapping.poll, Joins.check, Marks.stale
Host.flush, bind, sendState ── Tells ── end of frame ── bindings, state ── PanelExt.Link ── page
```

## comp/ (parts of `MidimapExt`)

| Module | Content |
|---|---|
| `binder` | `Binder`: `Host` on the TouchDesigner ports; `Bind`, `Receive`, `Drive`, `Poll`, `Flush` delegate |
| `surface` | `CompSurface`: `table_bindings`, `table_state`, page `Controls`, `PanelExt.Link`, frame end |
| `device`, `driver`, `ports` | The `Device` port; the driver of `Driver` or `in_driver`; `Inport`, `Outport`, `table_device` |
| `targets`, `owners` | `ParTargets`: the `Targets` port; `NetworkOwners`: the `Owners` port, `offered` pars |
| `store`, `files`, `undo` | `ParStore`, `FolderFiles` (atomic writes), `UndoStack` |
| `tables` | `cells`, `fill` of a table DAT |
| `pars`, `panelpars`, `pagepars`, `devpars` | Custom pars by page ([component.md](component.md)); `PAGES` order |
| `controls` | Page `Controls`: one par per control, `bindExpression`, `bindControls` |
| `help` | Help texts of the pars |

## panel/ (panel COMP, `td/panel/panel.tox`)

| Module | Content |
|---|---|
| `panel.py` | `PanelExt`: sockets through `WebLink`; messages to and from the host (`core/messages`) |
| `access.py`, `port.py`, `loading.py` | No TouchDesigner: HTTP answer and key check; `free` port; loading page |
| `mouse.py`, `keys.py`, `drops.py` | Mouse, wheel, right click; keys with Ctrl; drag items as core `Dropped` |
| `view.py`, `size.py`, `stall.py`, `place.py` | Held frame, paced resize, stall workaround, window place ([panel-host.md](panel-host.md)) |
| `share.py`, `qr.py`, `rebuild.py` | `window_qr`; `qrImage`; `Rebuildpanel` as a ThreadManager task |
| `panel.html`, `error.html`, `loading.html` | The built page; error and loading pages |
| `*_callbacks.py`, `*exec_*.py` | Callbacks of the panel COMP |

## base/ (TouchDesigner helpers)

| Module | Content |
|---|---|
| `extension` | `Extension`: base of `Binder` and `PanelExt`; `getExtension`, `requireExtension` |
| `params` | `setIfChanged`, `requirePar`, `sortPages`; `ParamManager` (custom pars created once) |
| `td`, `td.pyi` | TD globals for modules loaded with `import`, resolved from `__main__` |
| `threads` | `getThreadManager`: the ThreadManager of `TDResources`, typed |

## weblink/, export/

- `weblink/`: `WebLink`, `Codes`, `PanelCursor`, `painted` ([README](../src/midimap/td/weblink/README.md)).
- `export/bundle.py`: no TouchDesigner; `TOUCHDESIGNER`, `touchdesigner`, `tree`, `packed`, `rename`, `embedded`, `archive`; `PRIVATE`.
- `export/importer.py`: standard library only; `ZipFinder`, `install`, `uninstall`.
- `export/build.py`: `export`: the inert copy, `save`, `discard` ([export.md](export.md)).
- `export/defaults.py`, `library.py`: pars reset in the saved file; `fileFolder` expressions cleared.

## Browser host

| Path | Content |
|---|---|
| `browser/` | `Bridge`, `HANDLERS` (`inputs.py`), `BrowserDevice`, `Devices` (`devices.py`), `BrowserTargets`, `BrowserSurface`, `Mirror` |
| `web/src/host/` | `createMidimap`, `Client`, `WorkerTransport` (`link.ts`), `DropZone`, `Midi`, store, `Targets`, `ObjectAdapter` |
| `web/src/host/worker/` | `worker.ts`, `Server`, `Runtime`, `bridgeOf` (`python.ts`) |
| `web/src/adapters/` | Adapters, `RowListener`, `Hover`, `Overlay`, `frame`, `Marks`, `holdPresses`, `Tracker` ([adapters.md](adapters.md)) |
| `web/build/` | `sources.ts`, `wheel.ts`, `archive.ts` (`midimap.zip`), `project.ts`, `runtime.ts`, `vite.ts` (`midimap()`), `repo.ts`, `entries.ts` |
| `web/scripts/` | `pytest.ts`, `bridge.ts` and `bridge/`, `fresh.ts`, `watch.ts` |
| `web/demo.html`, `src/dev/` | Demo page, fixture host, `FakeXl3` (`xl3.ts`) |

- `web/build/sources.ts`: rule `BROWSER`, `.py` and `.tsv` of `core`, `drivers`, `browser`, `devices`; imports are not followed.
- `web/build/wheel.ts`: the entries of a fresh wheel (`uv build`) for the package build.
- `web/build/archive.ts`: packs `midimap.zip`; `withDevices` keeps the device folders of `midimap({ devices })`.
- `web/build/project.ts`: the app's device folders (`deviceFolder`) as entries `devices/<id>/`; `withEntries` adds them.
- `web/vite.config.ts` adds `repoRuntime()` on the dev server only.
