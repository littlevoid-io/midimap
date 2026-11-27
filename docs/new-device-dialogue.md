# New device: dialogue and tests

The questions to the human, and the tests of outputs and modes, during a probe. Probe COMP, rules, sending: [new-device-probe.md](new-device-probe.md).

## Dialogue

The human moves the controls; the agent asks once per batch and reads the log.

- First message: the plan, the number of batches, "reply `done` after each".
- A batch: one physical row or group of alike controls, left to right, by printed label.
- Before each batch: label it in the probe COMP (`store('gesture', ...)`), one label per batch.
- Example: "Row 1, the 8 knobs under the screen, left to right: each fully left, then slowly fully right. Reply `done`."
- After each batch ask: "did anything light up or show on the screen?"
- A mismatch between sources and controls: one follow-up for that control only.
- Expect 8-15 batches for 50 controls; at most 20.

| Control | Gesture |
|---|---|
| Knob, endless encoder | Fully left, then slowly fully right; then 3 slow clicks right, 1 fast spin; press if it clicks |
| Fader, slider | Bottom, slowly to the top, bottom |
| Button, key | Press and release twice; hold the second press 1 s |
| Pad | Soft hit, hard hit; hold and press harder |
| Wheel, touch strip | Full travel, then let go |
| Shift, Fn | Hold; move the first control of each row; release |
| Bank, mode, page buttons | Press each; move the first control of each row; go back to the start mode |
| Pedal, expression jacks | Only if something is plugged in |

- The summary's kind is a guess from values: a fast sweep of a knob can read as a button.
- Two values per press and release: momentary; one value per press, alternating: toggle in the device.
- Values only around 64, or near 1 and 127: relative; the fast spin shows acceleration.
- A knob that stops at both ends: end stops; an endless one turns on. Ask the human which.
- Ask the human where each unlabelled control sits, when the photo leaves it open.

## Outputs

- Order: one LED, then its row, then colours and brightness; rings; encoder positions; displays.
- Per message type: send one, ask "what changed, where?"; then the row, one question for all.
- Colours: the document's values for off, dim, full and a few palette entries.
- Ring or LED by value: the control's own message (type, channel, number) with 0, 64, 127.
- Encoder position: send a value, ask the human to turn one click: does it continue from there?
- Display: one short and one long ASCII text per documented field.
- Every LED once: a control without an LED among lit ones is a finding.

## Modes

- Host mode: send the enable; log the echo or answer; enable twice to see whether it answers again.
- Disable it; ask the human whether the device is back in its own mode.
- Modes and banks of the device: what the buttons send; whether control numbers change.
- Write the start and stop messages that midimap would send in the Modes table of the notes.
