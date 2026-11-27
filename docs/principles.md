# Principles

What Midimap is for, the rules its design follows, and what it leaves out. Structure: [architecture.md](architecture.md).

## Use

- Bind a MIDI controller to the parameters of a TouchDesigner network or a web app.
- Map a whole operator or GUI folder in one drag; Follow maps the selection as it changes.
- Keep several mappings per controller: pages, layers, presets.
- See and drive every binding on a panel: a TouchDesigner window, a browser tab, a phone.
- Add a controller by writing tables, without code in most cases.
- Keep maps and presets in version control: they are text files.

## One core, two hosts

- One Python core holds every rule: value math, pages, layers, presets, edits, device protocol.
- TouchDesigner runs it as modules; a browser runs the same files in Pyodide in a worker.
- Nothing is ported: no second implementation, no transpiler.
- Rejected: a rewrite in another language, Python-to-JS transpilers, a TypeScript core in TouchDesigner.
- The core reaches its host only through seven ports ([host-ports.md](host-ports.md)).
- Shared cases in `spec/` bind both hosts: vectors, event traces, the message schema ([spec.md](spec.md)).
- The core, the drivers and the devices import the standard library only.

## Devices as data

- A device is a folder: profile table, driver table, notes ([formats.md](formats.md)).
- Tables first: ports, start and stop messages, encoder encoding, value feedback.
- A `driver.py` only for what a table cannot express: RGB LEDs, display text, SysEx feedback.
- The catalog finds a folder by itself: nothing registers it.
- A project adds devices in its own folder (`Devicefolder`) without changing the library.

## The panel

- One web page, served by its host: a Web Server DAT in TouchDesigner, `mountPanel` in a web app.
- The same page draws in TouchDesigner's Web Render TOP and in any browser.
- The page draws host state and sends intents; the host decides every edit.
- The page loads nothing from the network: fonts and styles are inlined.

## Mapping as files

- The map is a tsv file (`Mapfile`); a preset is two tsv files: map rows and values.
- A file is written only when its text changes: an unchanged save leaves git clean.
- The parameter owns the value; Midimap stores no copy of it and adds nothing to target COMPs.
- Every edit is a plan (map before and after), applied as one undo step.
- On the web, presets are Midimap's own; panel libraries such as little-dialkit are targets.

## Panel access

Details: [panel.md](panel.md#other-machines), [panel-host.md](panel-host.md#server).

- The panel server listens on 127.0.0.1 only by default.
- Page and socket need the key `Panelkey` while `Panelkeyrequired` is on (default).
- Other machines: only with `Panelnetworkaccess` turned on; no TLS, trusted networks only.
- Network access without a key shows a warning on the COMP and in the panel header.
- `Panelurl` and its QR code are made on this machine; the key is sent nowhere else.
- A `driver.py` runs only from a device folder on disk, never from a table, message or the network.

## Not done

- No smoothing or interpolation: value math runs once per MIDI event.
- No per-frame Python in TouchDesigner; a poll runs 4 times a second.
- No bridge process between host and device or page.
- No edit depends on a modifier key.
- No aliases or migration code for renamed pars, files or targets.
- No MIDI sources beyond notes, CCs and pitch bend: no aftertouch, NRPN, 14-bit CC pairs.
- No device with a second port pair, timed message sequences or values read back.
- No compatibility between panel protocol versions: page and host must match.
- Page size is no concern: the panel is a production tool used offline.
