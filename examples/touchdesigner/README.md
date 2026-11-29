# Midimap in a TouchDesigner project

Two ways to add the midimap COMP to a TouchDesigner 2025 project: as a single tox file if you only use it, or as a git submodule if you want to update or change it with git.

## Release tox

1. Download `midimap.tox` from a GitHub release.
2. Drop it into the network, or set `externaltox` of a Base COMP to its path.

- The tox carries its Python modules: the project needs only this file.

## Submodule

1. Add the repo:
   ```sh
   git submodule add https://github.com/littlevoid-io/midimap.git vendor/midimap
   ```
2. Add `./vendor/midimap/src` to `extraPaths` in `TDPyEnvManagerContext.yaml`.
3. Add a Base COMP with `externaltox` `vendor/midimap/src/midimap/midimap.tox`, and `reloadcustom`, `reloadbuiltin` off.

- For a path that does not depend on the working folder, use an expression: `project.folder + '/vendor/midimap/src/midimap/midimap.tox'`.
- Clone and update: [development](../../docs/dev/development.md).

Next: [Midimap in TouchDesigner](../../docs/touchdesigner.md).
