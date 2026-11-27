# New device: marks, notes and report

The marks on each fact, the notes file of a device and the report an agent hands back. Method: [new-device.md](new-device.md). Examples: the reference devices' notes ([locations](new-device.md#locations)).

## Marks

| Mark | Meaning |
|---|---|
| `probed` | Seen on the device in this probe; date and firmware in the notes |
| `doc` | Vendor-published only: documents, firmware source, repo docs, data files (factory presets) |
| `script` | A vendor-shipped DAW script only; the notes name the script and version |
| `community` | Third-party only: forum, script, decoder of a vendor file; link in the notes |
| `assumed` | Inferred: a pattern continued, a grid cell chosen |

- Strength, strongest first: `probed`, `doc`, `script`, `community`, `assumed`.
- A fact confirmed by either of two sources: the stronger mark.
- A fact that needs two sources together: the weaker mark (a vendor file read with a community decoder: `community`).
- A probe that contradicts a document: `probed`, and a line under "Vendor document differs".
- A fact probed on part of a group: the rest stays `doc`.

## Notes

- One file per device; doc style of this repo: bullets and tables, about 100 lines.
- Every row of a table has a `Mark` cell ([marks](#marks)).
- Bytes in hex, two digits, spaced (`F0 7E 7F 06 01 F7`); CC and note numbers in decimal.
- To stay near 100 lines: banks and programs beyond the profiled one get one table row each, no prose.
- One row per group of controls (`Encoders 1-16`), never per control; each fact in one section.

Template (sections without content stay, with "None found" or "Not probed"):

```markdown
# <Vendor> <Model>

Protocol notes of the <Vendor> <Model> for its profile `profile.tsv` and <driver table | driver>.
Sources: <document, version, date read, URL>; scripts: <name, version>; probe <date>, OS, firmware.
<Without hardware: "Not probed: no hardware.">

## Ports
| OS | Port | Name | Use | Mark |
- Exact names per OS; what the `port`, `role`, `exclude` settings cannot express.

## Identity
- Request `F0 7E 7F 06 01 F7` on <port>; answer on <port> after <seconds>.
- Answer: <bytes>; manufacturer <id>, family <bytes>, model <bytes>, version <bytes>.

## Modes
| Mode | Enter | Exit | Answer | Mark |
- Start and stop midimap sends; what needs the host connect; programs and banks.

## Controls
| Controls | Message | Values | Mark |
- Controls that send nothing to the host; what Shift changes.

## Layout
| Row | Columns | Controls |
- The figure the grid comes from (document, section, page).

## Encoders
- Encoding, ticks per click slow and fast, each way; host-set position.

## Feedback
| Feedback | Message | Result | Mark |
- The source of each message form (document, script); what the device shows by itself.

## Not in the profile
- Controls and messages the profile cannot hold, and why; mirror ports.

## Vendor document differs
- <document statement> -> <what the probe showed>.

## Not tested
- What a later probe should check, with the gesture or message.
```

## Report

The agent's last message to the lead, in this order:

1. Files written, with paths.
2. Controls: one row per profile line (ranges kept).
3. Outputs: one row per feedback message type.
4. Modes: start and stop messages, what the device answers.
5. Not in the profile; vendor document differs; port names the format cannot express.
6. Open questions, numbered; each answerable by the lead or one yes/no question.
7. Checks: `tools.profilecheck` errors and warnings; `pytest` summary, tests failing only on the `Driver` menu named.
8. TouchDesigner state: probe COMP destroyed, nothing saved, device program restored; or "no hardware".

| Control | Kind | Message | Index | Mark |
|---|---|---|---|---|
| `k[1-8]` | `encoder` | CC 13-20 ch 16 | 13-20 | `probed` |

| Feedback | Message | Mark |
|---|---|---|
| Encoder LED colour | `F0 ... <index> <r> <g> <b> F7` | `probed` |
