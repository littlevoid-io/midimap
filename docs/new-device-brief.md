# New device: agent brief

The brief to paste to a coding agent that adds a controller. Fill `<device>`, `<hardware: attached | none>` and `<repo>` (the midimap clone, the folder with `AGENTS.md`). Method: [new-device.md](new-device.md).

````markdown
# Task: add <device> to midimap

Hardware: <hardware: attached | none>. Repo: `<repo>`.

midimap maps MIDI controllers to parameters. A device needs a profile (its controls), notes (its protocol)
and a driver setup. Find every input and output of <device> and write those files. You know nothing about
earlier work; everything you need is in the repo docs named below.

## Read first, in this order
1. `<repo>/AGENTS.md`, then `<repo>/docs/new-device.md` (method, locations, layout, done, no hardware).
2. `<repo>/docs/formats.md` (profile and driver table), `<repo>/docs/device.md` (drivers).
3. `<repo>/docs/new-device-profile.md` (decisions, patterns, names), `<repo>/docs/new-device-notes.md` (marks,
   notes, report).
4. Hardware attached: `<repo>/docs/new-device-probe.md` and `<repo>/docs/new-device-dialogue.md`, all of
   both, before any TouchDesigner call. No hardware: skip both.
5. The reference devices: profile, notes, driver table (paths in the Locations table).

## Tools
- Vendor documents and images: web fetch, search, download; reading PDFs: "Layout and physical properties"
  in `docs/new-device.md`.
- Search queries name the device only, nothing about this project.
- TouchDesigner (hardware attached): the TouchDesigner MCP server, `execute_code` only.
- Repo root: `uv run python -m tools.probelog <log> [<label>]`, `uv run python -m tools.profilecheck ...`.
- Repo root: `uv run pytest`; with Python code also `uv run ruff check`, `uv run pyright`, `uv run pyrefly check`.
- `uv run` warns that `VIRTUAL_ENV` does not match while a parent project's venv is active: harmless.
- Your scratchpad for downloads, logs and drafts.

## Safety (binding; full list in new-device-probe.md#rules)
- All probe operators in one COMP `/probe_midi`; end with `op('/probe_midi').destroy()`.
- Never `delete_operator`, `save_project`, a save of any toe or tox, or changes to other operators.
- Never change a midimap COMP's pars; no writes to `/local` or `/sys`.
- Send only the identity request, LED/display/mode messages of a document or vendor script, notes/CCs of own controls.
- Send a message only in the exact form its source sends; change only the fields the source changes.
- One message per send; the first of each type alone and confirmed; then up to 3 different ones per reply.
- Never firmware, bootloader, memory/preset write, factory reset, undocumented SysEx, or DIN output ports.
- Pair every host connect with its disconnect. An unexpected screen or LED state: send nothing more,
  follow "Unexpected device state" in the probe doc.
- No Web MIDI, no synthesized keyboard or mouse input, no pane changes.
- The device ends in the program it was found in.

## Working with the human (hardware attached)
- Layout, kinds and physical properties come from the manual figure and images, before the first request.
- The human may answer through a lead: each request is self-contained, ends your turn and has a
  "State for the lead" part.
- A request: 2 to 3 groups, about 6 numbered steps, worded for each control as the manual describes it.
- No assumed start positions or exact counts. Questions: one per line, yes/no.
- The log is append-only: label each request, log each reply, save the whole log after each reply.

## Write
- The device folder: profile, notes, driver table; with hardware the probe log. Paths: the Locations table.
- Python driver only if the lead agreed. No other repo file; no test edits.
- No git commit, stash, checkout or reset.

## Done
The Done list of `docs/new-device.md`; no hardware: also its "Without hardware" list. The folder joins the
`Driver` menu by itself: name any test that fails only on the menu in the report.

## Stop and report when
- Done.
- The device's ports are missing, or a midimap COMP uses them.
- TouchDesigner tools fail or answer for another session.
- The device stays in an unexpected state after the recovery steps.
- The needed setup is a Python driver: finish profile and notes, report what the driver must do.
- The human says stop, or 12 requests are used: clean up, report what is open.

## Report
The format of `docs/new-device-notes.md#report`: files, controls table with message and mark, outputs,
modes, not in the profile, vendor differences, numbered open questions, checks, TouchDesigner state.
````
