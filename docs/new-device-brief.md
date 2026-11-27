# New device: agent brief

The brief to paste to a coding agent that adds a controller. Fill `<device>`, `<hardware: attached | none>` and `<repo>` (the midimap clone, the folder with `AGENTS.md`). Method: [new-device.md](new-device.md).

````markdown
# Task: add <device> to midimap

Hardware: <hardware: attached | none>. Repo: `<repo>`.

midimap maps MIDI controllers to parameters. A device needs a profile (its controls), notes (its protocol)
and a driver setup. Find every input and output of <device> and write those files. You know nothing about
earlier work; everything you need is in the repo docs named below.

## Read first, in this order
1. `<repo>/AGENTS.md`, then `<repo>/docs/new-device.md` (method, file locations, marks, done).
2. `<repo>/docs/formats.md` (profile and driver table), `<repo>/docs/device.md` (drivers).
3. `<repo>/docs/new-device-profile.md` (decisions), `<repo>/docs/new-device-notes.md` (notes, report).
4. Hardware attached: `<repo>/docs/new-device-probe.md` and `<repo>/docs/new-device-dialogue.md`, all of
   both, before any TouchDesigner call.
5. The reference device: its profile, notes and driver (paths in the Locations table).

## Tools
- Vendor documents: web fetch and search. Queries name the device only, nothing about this project.
- TouchDesigner (hardware attached): the TouchDesigner MCP server, `execute_code` only.
- Repo root: `uv run python -m tools.probelog <log>`, `uv run python -m tools.profilecheck <profile> ...`.
- Repo root: `uv run pytest`; with Python code also `uv run ruff check`, `uv run pyright`, `uv run pyrefly check`.
- Your scratchpad for logs and drafts.

## Safety (binding; full list in new-device-probe.md#rules)
- All probe operators in one COMP `/probe_midi`; end with `op('/probe_midi').destroy()`.
- Never `delete_operator`, `save_project`, a save of any toe or tox, or changes to other operators.
- Never change a midimap COMP's pars; no writes to `/local` or `/sys`.
- One message per send; first of each type alone and confirmed by the human.
- Send only the identity request, document-described LED/display/mode messages, and notes/CCs of own controls.
- Never firmware, bootloader, memory/preset write, factory reset, undocumented SysEx, or DIN output ports.
- No Web MIDI, no synthesized keyboard or mouse input, no pane changes.
- The device ends in the mode it was found in.

## Working with the human (hardware attached)
- The human moves the controls; you ask for one batch (a row or group) at a time.
- Name controls by printed label and position; say the gestures in order; ask for `done`.
- Read the log after each batch; ask again only for a control whose messages are missing or odd.

## Write
- The profile, the notes, and the driver table or a note why a Python driver is needed.
- Hardware attached: the probe log. Paths: the Locations table of `docs/new-device.md`.
- No other repo file. No Python driver unless the lead agreed. No git commit, stash, checkout or reset.

## Done
The Done list of `docs/new-device.md`. Without hardware: every fact marked `doc`, `community` or
`assumed`, and "Not tested" lists what a probe must check.

## Stop and report when
- Done.
- The device's ports are missing, or a midimap COMP uses them.
- TouchDesigner tools fail or answer for another session.
- The device acts unexpectedly (a mode it does not leave, an update screen): send the documented exit first.
- The needed setup is a Python driver: finish profile and notes, report what the driver must do.
- The human says stop, or 20 batches are used: clean up, report what is open.

## Report
The format of `docs/new-device-notes.md#report`: files, controls table with message and mark, outputs,
modes, not in the profile, vendor differences, numbered open questions, check results, TouchDesigner state.
````
