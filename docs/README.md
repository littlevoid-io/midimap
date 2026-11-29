# Docs

Start: [README](../README.md) (TouchDesigner), [web/README](../web/README.md) (web apps).

## Using Midimap

- [Mapping](mapping.md): drops, groups, Follow, pages, pins, keys, how a value reaches a par.
- [Layers and actions](layers.md): shown layer, holds, Shift, built-in actions, button menu.
- [Presets](presets.md): live state, recall, change marks, target renames.
- [TouchDesigner](touchdesigner.md): the COMP in a project, entry points, panel on a phone.
- [Web app](browser.md): the browser host, adapters for lil-gui, Tweakpane, DialKit, own devices.
- [Device](device.md): port detection, automatic driver, reconnect, feedback, device folders.
- [Formats](formats.md): profile, driver table, map, values.
- [Troubleshooting](troubleshooting.md): device, paused timeline, panel, edits.

## Developing Midimap ([dev/](dev))

- [Architecture](dev/architecture.md): principles, layers, flows, data, host ports, write path.
- [Development](dev/development.md): setup, commands, reload, tests.
- [Release](dev/release.md): flow, where it breaks, tox check, hook.
- [TouchDesigner host](dev/touchdesigner-host.md): COMP network, saves, panel server, quit, export.
- [Browser host](dev/browser-host.md): worker, ports, npm package.
- [Panel page](dev/panel-page.md): transports, schema and version, web link, dev pages.

## Agent runbooks ([agents/](agents))

- [New device](agents/new-device.md): add a controller; [Python driver](agents/new-device-driver.md).
- [Saving the toxes](agents/saving-toxes.md): save `midimap.tox` and `panel.tox` from a default state.
- Rules for agents working in this repo: [AGENTS.md](../AGENTS.md).
