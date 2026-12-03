# Changelog

## 0.1.0 (unreleased)

- Python core with drivers for the Launch Control XL 3 and for any controller set up by a driver table.
- Devices as folders (`devices/<id>/`: profile, driver table, notes, optional driver module), found by the catalog; port naming in the driver table; option `device` of `createMidimap` and `devices` of `midimap()`.
- Mapping: drops, groups, Follow, pages, pins, layers with holds and Shift bindings, copy and paste, undo.
- Group on bindings of one group and of none: those join the group (`Add to <group>`). Ungroup on the tab of one control of a group.
- Page groups (`<operator>:<page>`): menu `Dropoperator` maps a dropped operator as one group, one group per parameter page, or the page its dialog shows. TouchDesigner: Alt + drop of an operator takes another mode (the page shown, or all pars), Alt + Shift the remaining one, Alt + drop of a par maps the page it sits on.
- Toggle `Dropinsequence` (par and browser flag, default on): a dropped operator or page fills the controls from the drop on in parameter order, not by type; moves, sorts and new pars of a group follow it.
- Toggle `Encodersteps` (par and browser flag, default on): a toggle on an encoder switches after `Encodertogglethreshold` steps of the encoder (par, default 1; on clockwise, off counter-clockwise), an int or menu moves one value per `Encoderstepthreshold` steps (par, default 4); an absolute encoder is put back to the middle when its travel runs out.
- Undo of values: a value change by a control is one undo step per parameter and gesture (writes less than 1 s apart, 3 s at most); toggle `Undovalues` (par, default on; browser flag, default off).
- A failed device start runs again, 1 s to 30 s apart; toggle `Autoreconnect` (par and browser flag, default on).
- `Driver` `auto` without a device found chooses again at each retry.
- TouchDesigner start: the device and presets start a frame after the extension, so the profile table is loaded (no `header []` error). `Load` sets `active` of `midiin` from `Active`: no load error from its expression, shown on `/local`.
- TouchDesigner quit: the panel closes its connections first (a stopping Web Server DAT waits 10 s per open one).
- Presets with a live state, change marks and target renames in preset files.
- TouchDesigner host: `midimap.tox` with an editing and performing panel, served locally with a key.
- Browser host in Pyodide and the npm package `@littlevoid/midimap` with adapters for lil-gui, Tweakpane and little-dialkit.
- Standalone tox export (`Exporttox`) and a wheel without the toxes (`uv build`).
- Release workflow: draft GitHub release with wheel, sdist, npm tarball and `midimap.tox`; npm and PyPI by trusted publishing.
- Package checks: publint, attw, the tarball in an app outside the repo, no tox in the wheel or sdist.
- Doc screenshots of the panel from the fixture host (`npm run screenshots`), taken again in CI and the release workflow.
- Examples: a Vite app, a TouchDesigner project.
