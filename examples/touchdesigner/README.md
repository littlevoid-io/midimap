# midimap in a TouchDesigner project

Two ways to add the midimap COMP to a TouchDesigner 2025 project.

| Way | For | Files in the project |
|---|---|---|
| Submodule | Projects that change or update midimap with git | `vendor/midimap` (this repo) |
| Release tox | Projects that only use midimap | `midimap.tox` of a GitHub release |

## Submodule

```sh
git submodule add https://github.com/littlevoid-io/midimap.git vendor/midimap
```

- `TDPyEnvManagerContext.yaml`, `extraPaths`: `./vendor/midimap/src`.
- Base COMP, `externaltox`: `vendor/midimap/src/midimap/midimap.tox`; `reloadcustom`, `reloadbuiltin` off.
- `externaltox` as an expression, independent of the working folder: `project.folder + '/vendor/midimap/src/midimap/midimap.tox'`.
- Device, panel: [README](../../README.md#touchdesigner); clone, update: [development](../../docs/development.md#setup).

## Release tox

- Download `midimap.tox` from the release; drop it into the network, or set `externaltox` of a Base COMP to its path.
- No `extraPaths`: the tox carries its modules (`_midimap` in its VFS).
- Contents, first start, limits: [export](../../docs/export.md).
