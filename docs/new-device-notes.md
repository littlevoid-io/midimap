# New device: notes and report

The notes file of a device and the report an agent hands back. Method: [new-device.md](new-device.md). Example: the reference device's notes ([locations](new-device.md#locations)).

## Notes

- One file per device; doc style of this repo: bullets and tables, about 100 lines.
- Every row of a table has a `Mark` cell: `probed`, `doc`, `community`, `assumed` ([marks](new-device.md#marks)).
- Bytes in hex, two digits, spaced (`F0 7E 7F 06 01 F7`); CC and note numbers in decimal.

Template (sections without content stay, with "None found" or "Not probed"):

```markdown
# <Vendor> <Model>

Protocol notes of the <Vendor> <Model> for its profile `<id>.tsv` and <driver table | driver `<id>`>.
Sources: <document, version, date read, URL>; probe <date>, firmware <version>.

## Ports
| OS | Port | Name | Use | Mark |
- Port names to set in `Inport`, `Outport` (generic driver).

## Identity
- Request `F0 7E 7F 06 01 F7` on <port>; answer on <port> after <seconds>.
- Answer: <bytes>; manufacturer <id>, family <bytes>, model <bytes>, version <bytes>.

## Modes
| Mode | Enter | Exit | Answer | Mark |
- Start and stop midimap sends; what the device does in between.

## Controls
| Controls | Message | Values | Mark |

## Layout
| Row | Columns | Controls |
- How the grid was taken from the photo; positions the human confirmed.

## Encoders
- Encoding, ticks per click, acceleration, host-set position.

## Feedback
| Feedback | Message | Result | Mark |

## Not in the profile
- Controls and messages the profile cannot hold, and why.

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
5. Not in the profile; vendor document differs.
6. Open questions, numbered; each answerable by the lead or one gesture.
7. Check results: `tools.profilecheck` errors and warnings, `pytest` summary.
8. TouchDesigner state: probe COMP destroyed, nothing saved, device mode restored.

| Control | Kind | Message | Index | Mark |
|---|---|---|---|---|
| `k[1-8]` | `encoder` | CC 13-20 ch 16 | 13-20 | `probed` |

| Feedback | Message | Mark |
|---|---|---|
| Encoder LED colour | `F0 ... <index> <r> <g> <b> F7` | `probed` |
