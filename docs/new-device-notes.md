# New device: notes and report

The notes file of a device and the report an agent hands back. Method: [new-device.md](new-device.md). Examples: the reference devices' notes ([locations](new-device.md#locations)).

## Notes

- One file per device; doc style of this repo: bullets and tables, about 100 lines.
- Every row of a table has a `Mark` cell: `probed`, `doc`, `script`, `community`, `assumed` ([marks](new-device.md#marks)).
- Bytes in hex, two digits, spaced (`F0 7E 7F 06 01 F7`); CC and note numbers in decimal.

Template (sections without content stay, with "None found" or "Not probed"):

```markdown
# <Vendor> <Model>

Protocol notes of the <Vendor> <Model> for its profile `profile.tsv` and <driver table | driver>.
Sources: <document, version, date read, URL>; scripts: <name, version>; probe <date>, OS, firmware.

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
8. TouchDesigner state: probe COMP destroyed, nothing saved, device program restored.

| Control | Kind | Message | Index | Mark |
|---|---|---|---|---|
| `k[1-8]` | `encoder` | CC 13-20 ch 16 | 13-20 | `probed` |

| Feedback | Message | Mark |
|---|---|---|
| Encoder LED colour | `F0 ... <index> <r> <g> <b> F7` | `probed` |
